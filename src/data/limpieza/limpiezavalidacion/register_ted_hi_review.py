
import pandas as pd

FILE = "data/processed/manual_review_labse.csv"

df = pd.read_csv(FILE).fillna("")
df["evaluacion"] = df["evaluacion"].astype(str)
df["observaciones"] = df["observaciones"].astype(str)

reviews = {
    20: ("Desalineado", "El texto en hindi no conserva el significado del intento de comprender a alguien."),
    21: ("Parcialmente correcto", "Conserva una reacción relacionada con la crueldad, pero cambia el sentido exacto."),
    22: ("Parcialmente correcto", "Conserva la idea de convertirse en un obstáculo, aunque cambia la formulación."),
    23: ("Correcto", "Ambas expresiones indican estar en buena forma o saludable."),
    24: ("Parcialmente correcto", "Conserva la referencia a presentar una historia, pero agrega información sobre los medios y el miedo."),
    25: ("Correcto", "Conserva el sentido irónico de la expresión como si me importara."),
    26: ("Parcialmente correcto", "Conserva la idea de que el hombre tenía muchas facetas, aunque la expresión es menos precisa."),
    27: ("Desalineado", "La traducción no conserva claramente la idea de que algo no fue realmente como parecía."),
    28: ("Correcto", "Ambas expresiones hablan de proporcionar más oxígeno al cerebro."),
    29: ("Correcto", "Conserva la idea de que se suele asumir que los artistas enfrentan dificultades."),
    30: ("Parcialmente correcto", "Mantiene la petición de informar sobre una visita, pero cambia la situación concreta."),
    31: ("Parcialmente correcto", "Conserva el apoyo y el escepticismo, pero cambia el sujeto y la formulación."),
    32: ("Parcialmente correcto", "Mantiene la referencia a recibir comida en espacios de asistencia, pero no conserva exactamente la situación."),
    33: ("Parcialmente correcto", "Conserva la idea de que alguien escribió algo, pero altera la referencia a lo escrito."),
    34: ("Parcialmente correcto", "El tema coincide, pero cambia contrainsurgencia por antiterrorismo y agrega Afganistán."),
    35: ("Correcto", "Ambas expresiones introducen una salvedad o complicación."),
    36: ("Correcto", "Conserva la idea de un contraste que destaca respecto al fondo."),
    37: ("Correcto", "Conserva la idea de identificarse como cuentacuentos."),
    38: ("Correcto", "Conserva la metáfora del camino y la idea de avanzar en una dirección."),
    39: ("Correcto", "Conserva la explicación de la comunicación neuronal mediante impulsos eléctricos.")
}

for index, (evaluation, observation) in reviews.items():
    df.at[index, "evaluacion"] = evaluation
    df.at[index, "observaciones"] = observation

df.to_csv(FILE, index=False)

print("\nTED2020 es-hi registrado correctamente.\n")
print(df.loc[list(reviews.keys()), "evaluacion"].value_counts())
print(f"\nTotal registrado: {len(reviews)}")
