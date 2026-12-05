
import argparse
import json
import time
from pathlib import Path

import torch

from datasets import load_dataset

from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    DataCollatorForSeq2Seq,
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
    set_seed
)

from peft import (
    LoraConfig,
    TaskType,
    get_peft_model
)


MODEL_NAME = "facebook/nllb-200-distilled-600M"

LANG_CODES = {
    "es": "spa_Latn",
    "ko": "kor_Hang",
    "ja": "jpn_Jpan",
    "hi": "hin_Deva"
}


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--train", required=True)
    parser.add_argument("--val", required=True)
    parser.add_argument("--output", required=True)

    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--batch_size", type=int, default=4)
    parser.add_argument("--grad_accum", type=int, default=4)
    parser.add_argument("--lr", type=float, default=1e-4)

    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--alpha", type=int, default=32)
    parser.add_argument("--max_length", type=int, default=96)
    parser.add_argument("--max_steps", type=int, default=-1)
    parser.add_argument("--eval_limit", type=int, default=0)

    args = parser.parse_args()

    set_seed(42)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("===== ENTRENAMIENTO NLLB + LoRA =====")
    print("GPU disponible:", torch.cuda.is_available())

    print("\nCargando tokenizador y modelo...")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL_NAME
    )

    model.config.use_cache = False

    print("\nConfigurando LoRA...")

    lora_config = LoraConfig(
        task_type=TaskType.SEQ_2_SEQ_LM,
        inference_mode=False,
        r=args.rank,
        lora_alpha=args.alpha,
        lora_dropout=0.05,
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "out_proj"
        ]
    )

    model = get_peft_model(
        model,
        lora_config
    )

    model.print_trainable_parameters()

    print("\nCargando datos...")

    dataset = load_dataset(
        "json",
        data_files={
            "train": args.train,
            "validation": args.val
        }
    )

    if args.eval_limit > 0:
        dataset["validation"] = (
            dataset["validation"]
            .shuffle(seed=42)
            .select(range(min(
                args.eval_limit,
                len(dataset["validation"])
            )))
        )

    print("Entrenamiento:", len(dataset["train"]))
    print("Validación:", len(dataset["validation"]))

    def preprocess(example):

        tokenizer.src_lang = LANG_CODES[
            example["src_lang"]
        ]

        tokenizer.tgt_lang = LANG_CODES[
            example["tgt_lang"]
        ]

        inputs = tokenizer(
            example["src"],
            text_target=example["tgt"],
            max_length=args.max_length,
            truncation=True
        )

        return inputs

    print("\nTokenizando datos...")

    tokenized = dataset.map(
        preprocess,
        remove_columns=dataset["train"].column_names
    )

    collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer,
        model=model,
        label_pad_token_id=-100,
        pad_to_multiple_of=8
    )

    training_args = Seq2SeqTrainingArguments(
        output_dir=str(output_dir / "checkpoints"),

        num_train_epochs=args.epochs,
        max_steps=args.max_steps,

        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,

        gradient_accumulation_steps=args.grad_accum,

        learning_rate=args.lr,

        fp16=torch.cuda.is_available(),

        logging_steps=5,

        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=2,

        prediction_loss_only=True,
        predict_with_generate=False,

        report_to="none",
        seed=42
    )

    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["validation"],
        data_collator=collator,
        processing_class=tokenizer
    )

    print("\nIniciando entrenamiento...")

    inicio = time.time()

    train_result = trainer.train()

    eval_result = trainer.evaluate()

    duracion = time.time() - inicio

    adapter_dir = output_dir / "adapter"

    model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)

    resultados = {
        "modelo_base": MODEL_NAME,
        "configuracion": vars(args),
        "train_metrics": train_result.metrics,
        "eval_metrics": eval_result,
        "duracion_segundos": duracion,
        "historial": trainer.state.log_history
    }

    with open(
        output_dir / "resultados.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            resultados,
            f,
            ensure_ascii=False,
            indent=2
        )

    print("\n===== ENTRENAMIENTO FINALIZADO =====")

    print("Adaptador guardado en:", adapter_dir)
    print("Resultados:", output_dir / "resultados.json")
    print("Pérdida de validación:", eval_result["eval_loss"])
    print("Duración en segundos:", round(duracion, 2))


if __name__ == "__main__":
    main()
