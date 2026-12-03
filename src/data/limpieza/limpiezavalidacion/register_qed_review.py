
import pandas as pd

FILE = "data/processed/manual_review_labse.csv"

df = pd.read_csv(FILE).fillna("").astype(str)

evaluaciones = {
    0: ("Correcto", "La operación matemática y el resultado coinciden."),
    1: ("Correcto", "27 multiplicado por 6 conserva el significado."),
    2: ("Parcialmente correcto", "Se conserva parte del diálogo, pero falta la descripción inicial y hay fragmentos poco claros."),
    3: ("Parcialmente correcto", "Conserva la división de 35 entre 7, pero agrega la tabla del 7."),
    4: ("Correcto", "Ambas expresiones indican que 3 cabe en 12."),
    5: ("Correcto", "Conserva la multiplicación y la suma del número que se lleva."),
    6: ("Parcialmente correcto", "Coincide en la explicación inicial, pero agrega contenido ajeno al fragmento español."),
    7: ("Parcialmente correcto", "Conserva la referencia al abogado, pero cambia el sentido de la frase final y omite información."),
    8: ("Correcto", "La multiplicación y el paso de restar coinciden."),
    9: ("Correcto", "La operación y la equivalencia de los resultados se conservan."),
    10: ("Parcialmente correcto", "Conserva la referencia a los seis exámenes, pero omite información sobre el promedio y contiene marcas de subtítulos."),
    11: ("Parcialmente correcto", "Se conserva la referencia a la ballena, pero el fragmento es incompleto y ambiguo."),
    12: ("Parcialmente correcto", "Coincide parcialmente con el diálogo, pero incorpora mucho contenido adicional."),
    13: ("Parcialmente correcto", "Conserva la distinción entre necesidades y problemas, pero agrega información que no aparece en el origen."),
    14: ("Parcialmente correcto", "Hay fragmentos de edición y texto corrupto; solo algunas instrucciones coinciden."),
    15: ("Parcialmente correcto", "El fragmento de Shakespeare coincide parcialmente, pero la traducción incorpora bastante diálogo adicional."),
    16: ("Correcto", "La referencia a etimología y extractos se conserva."),
    17: ("Correcto", "La operación 8 + 0 = 8 coincide."),
    18: ("Parcialmente correcto", "El fragmento es incompleto y ambiguo, aunque conserva la referencia a Teobaldo."),
    19: ("Parcialmente correcto", "Coinciden las calles cerradas y la ayuda de las autoridades, pero se agrega contenido sobre niños y actividades."),
}

for index, (evaluacion, observacion) in evaluaciones.items():
    df.loc[index, "evaluacion"] = evaluacion
    df.loc[index, "observaciones"] = observacion

df.to_csv(FILE, index=False, encoding="utf-8-sig")

print("\nQED es-hi registrado correctamente.\n")
print(df.loc[0:19, "evaluacion"].value_counts())
print("\nTotal registrado:", len(evaluaciones))
