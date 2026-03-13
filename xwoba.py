import os
import joblib
import pandas as pd
import numpy as np
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from tkinter import Tk, filedialog
import comtypes.client  

# Path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

# User Connfigurations
TEAM_NAME = 'ORE_BEA'
TEMPLATE_FILE = os.path.join(SCRIPT_DIR, 'Template.pptx')
NAME = 'xwoba_beavs'
MODEL_FILE = os.path.join(PROJECT_ROOT, 'model.pkl')
IS_PITCHERS = True  # Set to True for pitchers, False for hitters

# Output folder setup 
output_base = os.path.join(SCRIPT_DIR, 'output')
output_folder = os.path.join(output_base, NAME)
os.makedirs(output_folder, exist_ok=True)
PPT_OUTPUT = os.path.join(output_folder, f"{NAME}.pptx")
PDF_OUTPUT = os.path.join(output_folder, f"{NAME}.pdf")

# Standard file choosing with error 
root = Tk()
root.withdraw()  
csv_file = filedialog.askopenfilename(title="Select CSV File", filetypes=[("CSV Files", "*.csv")])
if not csv_file:
    raise Exception("No file selected. Exiting.")

# Calculations and data processing
data = pd.read_csv(csv_file)
model = joblib.load(MODEL_FILE)

features = ['ExitSpeed', 'Angle']
hit_results = ['Single', 'Double', 'Triple', 'HomeRun']

def get_result(row):
    if row['PitchCall'] == 'HitByPitch':
        return 'HitByPitch'
    elif row['KorBB'] == 'Walk':
        return 'Walk'
    elif row['KorBB'] == 'Strikeout':
        return 'Out'
    elif row['PitchCall'] == 'InPlay':
        if row['PlayResult'] in hit_results:
            return row['PlayResult']
        else:
            return 'Out'
    else:
        return None

data['Result'] = data.apply(get_result, axis=1)

data = data.sort_values(['GameID', 'Inning', 'Top/Bottom', 'PAofInning', 'PitchofPA'])
final_pitches = data.groupby(['GameID', 'Inning', 'Top/Bottom', 'PAofInning']).tail(1).copy()
final_pitches = final_pitches[final_pitches['Result'].notnull()]

# Filter by team
if IS_PITCHERS:
    team_data = final_pitches[final_pitches['PitcherTeam'] == TEAM_NAME]
else:
    team_data = final_pitches[final_pitches['BatterTeam'] == TEAM_NAME]

woba_weights = {
    'Out': 0.000, 'Single': 0.890, 'Double': 1.270,
    'Triple': 1.620, 'HomeRun': 2.100, 'HitByPitch': 0.720, 'Walk': 0.690
}

num_to_label = {0: 'Out', 1: 'Single', 2: 'Double', 3: 'Triple', 4: 'HomeRun'}

team_data['woba'] = team_data['Result'].map(woba_weights)

bip_mask = team_data['PitchCall'] == 'InPlay'
probabilities = model.predict_proba(team_data.loc[bip_mask, features])
woba_weights_list = [woba_weights[num_to_label[c]] for c in model.classes_]
xwoba_bip = np.sum(probabilities * woba_weights_list, axis=1)

team_data.loc[bip_mask, 'xwoba'] = xwoba_bip
team_data.loc[~bip_mask, 'xwoba'] = team_data.loc[~bip_mask, 'Result'].map(woba_weights)

player_col = 'Pitcher' if IS_PITCHERS else 'Batter'
player_summary = team_data.groupby(player_col)[['woba', 'xwoba']].mean().reset_index()
player_summary['PA'] = team_data.groupby(player_col).size().values

# Formatting
def flip_name(name):
    if ',' in name:
        last, first = [x.strip() for x in name.split(',', 1)]
        return f"{first} {last}"
    return name

player_summary[player_col] = player_summary[player_col].apply(flip_name)
# Sort by xwoba: ascending=True for pitchers (worst to best), ascending=False for hitters (best to worst)
player_summary = player_summary.sort_values('xwoba', ascending=IS_PITCHERS)

# Printing the results to Powerpoint
prs = Presentation(TEMPLATE_FILE)
slide = prs.slides[0]  # Use first slide, or adjust as needed

rows = len(player_summary) + 1
cols = 4
left = Inches(1)
top = Inches(1)
width = Inches(9)
height = Inches(0.75)

table = slide.shapes.add_table(rows, cols, left, top, width, height).table

# Remove table shading
for row in table.rows:
    for cell in row.cells:
        cell.fill.background()  # Makes the cell transparent

# Set headers
player_type = 'Pitcher' if IS_PITCHERS else 'Batter'
headers = [player_type, 'PA', 'wOBA', 'xwOBA']
for col_index, header in enumerate(headers):
    cell = table.cell(0, col_index)
    cell.text = header
    for paragraph in cell.text_frame.paragraphs:
        for run in paragraph.runs:
            run.font.name = 'Beaver Bold'
            run.font.size = Pt(14)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0, 0, 0)
        paragraph.alignment = PP_ALIGN.CENTER

# Fill table rows
for row_index, (_, row) in enumerate(player_summary.iterrows(), start=1):
    row_values = [row[player_col], str(int(row['PA'])), f"{row['woba']:.3f}", f"{row['xwoba']:.3f}"]
    for col_index, value in enumerate(row_values):
        cell = table.cell(row_index, col_index)
        cell.text = value

        for paragraph in cell.text_frame.paragraphs:
            for run in paragraph.runs:
                if col_index == 0:  # Player names only
                    run.font.name = 'Beaver Bold'
                    run.font.size = Pt(12)
                else:
                    run.font.size = Pt(12)  # Keep default font for numbers
                    run.font.bold = True

            paragraph.alignment = PP_ALIGN.CENTER  # Center text in each cell

# Save new file
prs.save(PPT_OUTPUT)
print(f"PowerPoint saved as {PPT_OUTPUT}")

# Powerpoint to PDF
def PPTtoPDF(inputFileName, outputFileName, formatType=32):
    powerpoint = comtypes.client.CreateObject("Powerpoint.Application")
    powerpoint.Visible = 1

    if not outputFileName.lower().endswith('.pdf'):
        outputFileName += ".pdf"

    # PowerPoint needs backslashes in path
    inputFileName = inputFileName.replace('/', '\\')
    outputFileName = outputFileName.replace('/', '\\')

    deck = powerpoint.Presentations.Open(inputFileName, WithWindow=False)
    deck.SaveAs(outputFileName, formatType)
    deck.Close()
    powerpoint.Quit()

ppt_path = os.path.abspath(PPT_OUTPUT)
pdf_path = os.path.abspath(PDF_OUTPUT)

PPTtoPDF(ppt_path, pdf_path)
print(f"PDF saved to {PDF_OUTPUT}")