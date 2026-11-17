import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

url_supabase = os.getenv("SUPABASE_URL")
chave_supabase = os.getenv("SUPABASE_KEY")

if not url_supabase or not chave_supabase:
    raise ValueError("Configurações do Supabase não encontradas no .env")

supabase = create_client(url_supabase, chave_supabase)