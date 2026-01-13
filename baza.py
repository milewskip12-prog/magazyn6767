import streamlit as st
from supabase import create_client, Client

# Konfiguracja połączenia z Supabase
# Dane te należy dodać w Streamlit Cloud: Settings -> Secrets
try:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    supabase: Client = create_client(url, key)
except Exception:
    st.error("Błąd: Brak konfiguracji Secrets (SUPABASE_URL i SUPABASE_KEY).")
    st.stop()

st.set_page_config(page_title="Panel Administratora - Kategorie", layout="wide")
st.title("🗂️ Zarządzanie Kategoriami")

# --- SEKCJA: DODAWANIE ---
st.header("Dodaj nową kategorię")
with st.form("form_dodawania", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        nowa_nazwa = st.text_input("Nazwa kategorii *")
    with col2:
        nowy_opis = st.text_input("Opis (opcjonalnie)")
    
    submit_button = st.form_submit_button("Zapisz w bazie")

if submit_button:
    if nowa_nazwa:
        # Przygotowanie danych do wysłania
        payload = {"nazwa": nowa_nazwa, "opis": nowy_opis if nowy_opis else None}
        try:
            supabase.table("kategorie").insert(payload).execute()
            st.success(f"Dodano kategorię: {nowa_nazwa}")
            st.rerun()
        except Exception as e:
            st.error(f"Wystąpił błąd: {e}")
    else:
        st.warning("Pole 'Nazwa' jest wymagane.")

st.divider()

# --- SEKCJA: LISTA I USUWANIE ---
st.header("Lista kategorii")

def fetch_data():
    return supabase.table("kategorie").select("*").order("id").execute()

response = fetch_data()
kategorie = response.data

if kategorie:
    # Nagłówki tabeli
    h_col1, h_col2, h_col3, h_col4 = st.columns([1, 3, 4, 2])
    h_col1.write("**ID**")
    h_col2.write("**Nazwa**")
    h_col3.write("**Opis**")
    h_col4.write("**Akcja**")

    for kat in kategorie:
        c1, c2, c3, c4 = st.columns([1, 3, 4, 2])
        c1.write(kat['id'])
        c2.write(kat['nazwa'])
        c3.write(kat['opis'] if kat['opis'] else "---")
        
        # Przycisk usuwania z unikalnym kluczem
        if c4.button("Usuń", key=f"del_{kat['id']}", type="secondary"):
            try:
                supabase.table("kategorie").delete().eq("id", kat['id']).execute()
                st.toast(f"Usunięto kategorię {kat['nazwa']}")
                st.rerun()
            except Exception as e:
                st.error(f"Błąd podczas usuwania: {e}")
else:
    st.info("Baza kategorii jest obecnie pusta.")
