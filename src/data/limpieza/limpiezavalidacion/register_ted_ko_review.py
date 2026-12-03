
import pandas as pd

FILE = "data/processed/manual_review_labse.csv"

df = pd.read_csv(FILE)

df["evaluacion"] = df["evaluacion"].fillna("").astype(str)
df["observaciones"] = df["observaciones"].fillna("").astype(str)

clasificaciones = {
    60: ("Desalineado", "No pudo terminar algo frente a una expresión sobre comer toda la carne."),
    61: ("Desalineado", "Competencia e inversión frente a bombardeos y extinción."),
    62: ("Correcto", "Ambas expresiones indican lluvia intensa."),
    63: ("Desalineado", "Acallar dudas frente a dejar de consumir cannabis."),
    64: ("Parcialmente correcto", "Conserva que la persona es inteligente, pero omite parte del original."),
    65: ("Parcialmente correcto", "Conserva la pérdida de un billete, pero cambia el sentido de entrada por dinero."),
    66: ("Desalineado", "No salir malparado no equivale a no ser menospreciado."),
    67: ("Correcto", "Conserva la idea de agotamiento de recursos o bajas tasas reproductivas."),
    68: ("Parcialmente correcto", "Conserva el uso del teléfono, pero omite hacerlo por cuenta propia."),
    69: ("Correcto", "Conserva que la persona luchó en Cachemira."),
    70: ("Correcto", "Conserva la mejora de eficacia y modernización de las prótesis."),
    71: ("Correcto", "Conserva la idea de una regulación excesiva de la educación superior india."),
    72: ("Correcto", "Conserva la hipótesis sobre la antigüedad de la comedia como forma de comunicación."),
    73: ("Correcto", "Conserva la comparación de conexiones neuronales y las referencias geográficas."),
    74: ("Correcto", "Conserva la comparación sobre costumbres heredadas y lógica."),
    75: ("Correcto", "Conserva la relación entre CERN y el Gran Colisionador de Hadrones."),
    76: ("Correcto", "Conserva la formación de una estatua a partir de partículas de polvo."),
    77: ("Correcto", "Conserva la idea de que la especialización puede limitar o desviar el progreso."),
    78: ("Correcto", "Conserva la recuperación espontánea del mono de la izquierda."),
    79: ("Correcto", "Ambas expresiones comunican una reacción positiva.")
}

for index, (evaluacion, observacion) in clasificaciones.items():
    df.loc[index, "evaluacion"] = evaluacion
    df.loc[index, "observaciones"] = observacion

df.to_csv(FILE, index=False, encoding="utf-8-sig")

print("TED2020 es-ko registrado correctamente.")
print("\nClasificaciones:")
print(df.loc[list(clasificaciones.keys()), "evaluacion"].value_counts())
print("\nTotal registrado:", len(clasificaciones))
