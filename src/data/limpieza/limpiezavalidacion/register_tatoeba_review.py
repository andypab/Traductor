
import pandas as pd

FILE = "data/processed/manual_review_labse.csv"

df = pd.read_csv(FILE).fillna("").astype(str)

evaluaciones = {
    80: ("Correcto", "Traducción equivalente: por favor, avancen."),
    81: ("Parcialmente correcto", "El japonés expresa posibilidad de decir algo así, con un matiz distinto de capacidad."),
    82: ("Correcto", "Ambas expresiones indican que consiguió trabajo como mecanógrafa."),
    83: ("Correcto", "Conserva el significado de que las miradas se cruzaron."),
    84: ("Correcto", "Conserva la idea de que jamás haría trampa en un examen."),
    85: ("Correcto", "Expresa que se enfurece con facilidad."),
    86: ("Correcto", "Ambas expresiones indican que reprobó el examen."),
    87: ("Correcto", "Pregunta si puede probarse una prenda."),
    88: ("Correcto", "Conserva la idea de aprender a controlar el carácter."),
    89: ("Parcialmente correcto", "El japonés indica seis peniques por segundo, mientras que el español indica seis centavos."),
    90: ("Correcto", "Equivale a dar la palabra o prometer algo."),
    91: ("Correcto", "Traducción equivalente: detesto a los mentirosos."),
    92: ("Correcto", "Conserva la expresión de que hace muchísimo frío."),
    93: ("Correcto", "Ambas expresiones indican que se trata de un malentendido."),
    94: ("Correcto", "Conserva la advertencia sobre Santa Claus y portarse bien."),
    95: ("Correcto", "Pregunta si ha recibido noticias de ella últimamente."),
    96: ("Correcto", "Solicitud equivalente de transporte a la oficina de correos."),
    97: ("Correcto", "Valor se interpreta como valentía, equivalente al término japonés utilizado."),
    98: ("Correcto", "Conserva la idea de que Tom sabe cómo hacer feliz a Mary."),
    99: ("Correcto", "Conserva la valoración positiva de la composición y sus pocos errores."),
}

for index, (evaluacion, observacion) in evaluaciones.items():
    df.loc[index, "evaluacion"] = evaluacion
    df.loc[index, "observaciones"] = observacion

df.to_csv(FILE, index=False, encoding="utf-8-sig")

print("\nTatoeba es-ja registrado correctamente.\n")
print(df.loc[80:99, "evaluacion"].value_counts())
print("\nTotal registrado:", len(evaluaciones))
