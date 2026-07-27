import pandas as pd
import plotly.subplots as sp
import plotly.graph_objects as go

def plot_subplots(csv_file, x_column, y_columns_list, rows, cols):
    # Charger le fichier CSV avec un point-virgule comme séparateur
    # et convertir les décimales françaises en nombres Python
    df = pd.read_csv(csv_file, delimiter=';', decimal=',')
    df.columns = df.columns.str.strip()

    # Fonction utilitaire pour convertir une colonne si elle contient des nombres
    def _try_convert_numeric(series):
        try:
            values = series.astype(str).str.replace(',', '.', regex=False)
            numeric = pd.to_numeric(values, errors='coerce')
            if numeric.notna().all():
                return numeric
        except Exception:
            pass
        return series

    # Si x_column est numérique, trier par cette colonne pour un tracé cohérent
    if x_column in df.columns:
        df[x_column] = _try_convert_numeric(df[x_column])
        if pd.api.types.is_numeric_dtype(df[x_column]):
            df = df.sort_values(by=x_column)

    # Convertir les colonnes de tracé en numérique lorsqu'elles le peuvent
    for group in y_columns_list:
        for y_column in group:
            if y_column in df.columns:
                df[y_column] = _try_convert_numeric(df[y_column])

    # Créer une figure de sous-graphiques avec une disposition en matrice
    fig = sp.make_subplots(rows=rows, cols=cols, shared_xaxes=True)
    print(df.columns)
    
    # Ajouter des graphiques à la figure
    for i, y_columns in enumerate(y_columns_list):
        row = i // cols + 1
        col = i % cols + 1
        for y_column in y_columns:
            fig.add_trace(go.Scatter(x=df[x_column], y=df[y_column], mode='lines', name=y_column), row=row, col=col)
        fig.update_xaxes(showticklabels=True, row=row, col=col)
    
    # Mettre à jour la mise en page de la figure
    fig.update_layout(height=300*rows, title_text=f"Tracés de sous-graphiques du fichier {csv_file}")
    
    # Afficher la figure
    fig.show()

# Exemple d'utilisation
csv_file = 'AIOv05_R_P8_TEST_01052026_1093.csv'  # Remplacez par le chemin de votre fichier CSV
x_column = 'T'  # Remplacez par la colonne à utiliser pour l'axe des x
y_columns_list = [

    [f'C{x+1}occupied_offset' for x in [0]],  # Subplot 2 avec offsets occupés
    [f'C{x+1}_raw' for x in [0]],  # Subplot 3 avec values raw
    [f'C{x+1}_speed_offset' for x in [0]],  # Subplot 5 avec vitesses
    [f'C{x+1}_drift_slopes' for x in [0]],  # Subplot 6 avec drift slopes
    
]
rows = 4  # Nombre de lignes dans la matrice de sous-graphiques
cols = 2  # Nombre de colonnes dans la matrice de sous-graphiques

plot_subplots(csv_file, x_column, y_columns_list, rows, cols)