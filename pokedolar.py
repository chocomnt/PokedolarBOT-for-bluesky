from atproto import Client, client_utils
from dotenv import load_dotenv
import os
import requests
import random
import time
from datetime import datetime

load_dotenv()

def get_dolar():
    try:
        url = "https://economia.awesomeapi.com.br/last/USD-BRL"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            cotacao = round(float(data['USDBRL']['bid']), 2)  # Arredonda para 2 casas decimais
            return cotacao
        else:
            print("Erro ao acessar a API: ", response.status_code)
            return None
    except Exception as e:
        print("Erro ao acessar a API: ", e)
        return None

def get_pkmn():
    numero = int(get_dolar() * 100)  # Garante que seja um número inteiro
    try:
        url = f"https://pokeapi.co/api/v2/pokemon/{numero}/"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            nome = data['name']
            pokemon_id = data['id']
            return nome, pokemon_id
        else:
            print("Erro ao acessar pokeAPI: ", response.status_code)
            return None, None, None
    except Exception as e:
        print("Erro ao acessar a API: ", e)
        return None, None, None

def get_image(numero:int , pasta: str = r"/home/ubuntu/pokedolarbsky/img") -> list[str]:
    prefixo = f"{numero:04d}"
    resultado = []
    with os.scandir(pasta) as entries:
        for entry in entries:
            if entry.is_file() and entry.name.startswith(prefixo):
                resultado.append(entry.path)
    imagem = random.choice(resultado)  
    return imagem    

def main():
    username = os.getenv('LOGIN_BSKY')
    password = os.getenv('PASSWORD_BSKY')
    
    print("Iniciando PokeDolar Bot...")
    print(f"Login com: {username}")
    
    client = Client()
    client.login(username, password)
    print("Login bem sucedido!")

    ultima_cotacao = 0.0
    intervalo = 600  # 10 minutos

    print(f"Monitorando cotação do dólar a cada {intervalo/60} minutos...")
    
    while True:
        try:
            cotacao_atual = get_dolar()
            print(f"Cotação atual: R$ {cotacao_atual:.2f}")
            
            if cotacao_atual and (ultima_cotacao is None or abs(cotacao_atual - ultima_cotacao) >= 0.01):
                pokemon_name, pokemon_id = get_pkmn()
                print(f"Pokémon selecionado: {pokemon_name} (#{pokemon_id})")
                
                if pokemon_id:
                    imgPokemon = get_image(pokemon_id)
                    print(f"Imagem baixada: {imgPokemon}")
                    
                    if imgPokemon:
                        with open(imgPokemon, 'rb') as f:
                            img_data = f.read()
                            print("Fazendo upload da imagem...")
                            upload = client.com.atproto.repo.upload_blob(img_data)

                        if(cotacao_atual > ultima_cotacao):
                            text = client_utils.TextBuilder()
                            text.text(f"📈 O dólar SUBIU para R$ {cotacao_atual:.2f} 📈\n")
                            text.text(f"#{pokemon_id} - {pokemon_name}\n")
                            text.tag("#pokemon", "pokemon")
                            text.text(" ")
                            text.tag("#dolar", "dolar")
                            
                            client.send_post(
                                text=text,
                                embed={
                                    "$type": "app.bsky.embed.images",
                                    "images": [{
                                        "image": upload.blob,
                                        "alt": f"Imagem do Pokémon {pokemon_name}"
                                    }]
                                }
                            )

                        elif(cotacao_atual < ultima_cotacao):
                            text = client_utils.TextBuilder()
                            text.text(f"📉 O dólar CAIU para R$ {cotacao_atual:.2f} 📉\n")
                            text.text(f"#{pokemon_id} - {pokemon_name}\n")
                            text.tag("#pokemon", "pokemon")
                            text.text(" ")
                            text.tag("#dolar", "dolar")
                            
                            client.send_post(
                                text=text,
                                embed={
                                    "$type": "app.bsky.embed.images",
                                    "images": [{
                                        "image": upload.blob,
                                        "alt": f"Imagem do Pokémon {pokemon_name}"
                                    }]
                                }
                            ) 
                        
                        ultima_cotacao = cotacao_atual
                else:
                    print("Erro: Não foi possível obter dados do Pokémon")
            else:
                print("Sem alterações significativas na cotação")
                
            print(f"Aguardando {intervalo} segundos até a próxima verificação...")
            time.sleep(intervalo)
            
        except Exception as e:
            print(f"Erro no loop principal: {e}")
            time.sleep(60)

if __name__ == '__main__':
    main()
