import json
from pathlib import Path
import pandas as pd
import streamlit as st
from predictor import load_model, predict

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Tünetből mintázat | Neurális háló', page_icon='🧠', layout='wide')

@st.cache_resource
def resources():
    return load_model()

model, features = resources()
results = json.loads((ROOT / 'training_results.json').read_text(encoding='utf-8'))
st.caption('GÉPI TANULÁS • FÉLÉVES PROJEKT')
st.title('Tünetből mintázat')
st.write('Válassz tüneteket, és nézd meg a neurális háló öt legmagasabb pontszámú betegségcímkéjét.')
st.info('Oktatási demó, szintetikus adatokon tanítva. Nem orvosi diagnózis; a modellpontszám nem igazolt betegségvalószínűség.')

with st.sidebar:
    st.header('A modell')
    st.write('MLP • 256 → 128 rejtett neuron')
    st.metric('Tünetek', '377')
    st.metric('Betegségek', '640')
    st.caption('A tünetek és betegségek neve az eredeti dataset angol címkéit követi.')
    st.divider()
    st.write('**Hogyan használd?**')
    st.write('1. Keress tüneteket a listában.\n2. Válassz ki egyet vagy többet.\n3. Kattints a Kiértékelés gombra.')

if 'symptoms' not in st.session_state:
    st.session_state.symptoms = []

def example():
    st.session_state.symptoms = ['dizziness', 'fainting', 'nausea']
    st.session_state.pop('prediction', None)

def clear():
    st.session_state.symptoms = []
    st.session_state.pop('prediction', None)

def invalidate():
    st.session_state.pop('prediction', None)

left, right = st.columns([1.1, 1], gap='large')
with left:
    st.subheader('1. Tünetek kiválasztása')
    st.multiselect('Kereshető tünetlista', sorted(features), key='symptoms', on_change=invalidate,
                   placeholder='Például: cough, headache, nausea')
    st.caption('A ki nem választott tünetek 0 értéket kapnak; a modell nem különíti el az ismeretlen és a hiányzó tünetet.')
    a, b = st.columns(2)
    a.button('Példa betöltése', on_click=example, width='stretch')
    b.button('Kiválasztás törlése', on_click=clear, width='stretch')
    st.caption(f'{len(st.session_state.symptoms)} kiválasztott tünet')
    if st.button('Kiértékelés', type='primary', width='stretch'):
        if not st.session_state.symptoms:
            st.warning('Válassz legalább egy tünetet!')
        else:
            st.session_state.prediction = predict(model, features, st.session_state.symptoms)
with right:
    st.subheader('2. Eredmények')
    if 'prediction' not in st.session_state:
        st.write('A kiértékelés után itt jelenik meg az öt találat és a hozzájuk tartozó modellpontszám.')
    else:
        rows = st.session_state.prediction
        st.success(f"Legmagasabb pontszámú címke: **{rows[0]['Betegség']}**")
        frame = pd.DataFrame(rows)
        st.dataframe(frame, hide_index=True, width='stretch',
                     column_config={'Modellpontszám (%)': st.column_config.ProgressColumn(
                         'Modellpontszám (%)', min_value=0, max_value=100, format='%.2f%%')})
        st.caption('Az öt érték összege nem feltétlenül 100%, mert a modell összesen 640 címke között osztja el a pontszámokat.')

st.divider()
with st.expander('Mérési eredmények és adatok'):
    score = results['test']
    a, b, c = st.columns(3)
    a.metric('Teszt accuracy', f"{score['accuracy'] * 100:.2f}%")
    b.metric('Teszt macro F1', f"{score['macro_f1'] * 100:.2f}%")
    c.metric('Tesztesetek', f"{results['test_rows']:,}".replace(',', ' '))
    st.write('151 426 tanítóeset • 37 856 teszteset • 640 megtartott betegség. Az azonos tünetmintákat a felosztásnál együtt kezeltük.')
    st.caption('A fenti mutatók a mentett kísérletből származnak; az oldal nem tanítja újra a modellt.')
