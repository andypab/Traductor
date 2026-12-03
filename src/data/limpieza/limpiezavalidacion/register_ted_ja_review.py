
import pandas as pd

FILE = "data/processed/manual_review_labse.csv"

df = pd.read_csv(FILE)

# Asegurar que las columnas acepten texto
df["evaluacion"] = df["evaluacion"].fillna("").astype(str)
df["observaciones"] = df["observaciones"].fillna("").astype(str)

# Clasificaciones por ID (índice del CSV)
clasificaciones = {
    40: ("Desalineado", "Digestión frente a músculos y órganos."),
    41: ("Desalineado", "Los textos tratan temas diferentes."),
    42: ("Desalineado", "Introducción de un ejemplo frente a una afirmación teórica."),
    43: ("Parcialmente correcto", "Ambos hablan de charlas, pero el contenido no coincide completamente."),
    44: ("Desalineado", "No conserva la idea de reconocimiento previo."),
    45: ("Parcialmente correcto", "Ambos expresan una situación que afecta a alguien, con distinto matiz."),
    46: ("Parcialmente correcto", "Menciona las notas adhesivas, pero cambia la acción."),
    47: ("Parcialmente correcto", "Traduce la primera parte y omite el regreso a la antesala."),
    48: ("Correcto", "Conserva el saludo y la referencia a la zarigüeya."),
    49: ("Desalineado", "Centrarse en algo no equivale a que sea un problema."),
    50: ("Correcto", "Conserva la idea de que realizar todo parece difícil."),
    51: ("Parcialmente correcto", "Conserva la llegada al pueblo, pero agrega información."),
    52: ("Parcialmente correcto", "Retoma el contexto, aunque cambia la formulación y el significado específico."),
    53: ("Correcto", "Conserva el agradecimiento hacia Howard."),
    54: ("Correcto", "Conserva la idea de recibir crédito por el trabajo ajeno."),
    55: ("Correcto", "Conserva el propósito de comunicar el atractivo de la ciencia y la ingeniería."),
    56: ("Correcto", "Conserva la relación entre la opinión sobre Trump y los republicanos."),
    57: ("Correcto", "Conserva la presentación y referencia a la historia personal."),
    58: ("Correcto", "Equivalencia contextual entre estar a favor de la vida y oponerse al aborto."),
    59: ("Correcto", "Conserva la idea de gratificación inmediata beneficiosa.")
}

for index, (evaluacion, observacion) in clasificaciones.items():
    df.loc[index, "evaluacion"] = evaluacion
    df.loc[index, "observaciones"] = observacion

df.to_csv(FILE, index=False, encoding="utf-8-sig")

print("TED2020 es-ja registrado correctamente.")
print("\nClasificaciones:")
print(df.loc[list(clasificaciones.keys()), "evaluacion"].value_counts())
print("\nTotal registrado:", len(clasificaciones))
