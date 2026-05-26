from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import markdownify
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re
import numpy as np
from urllib.parse import urljoin

def scrap(url,xpath,path_save):
    # Configurações para o navegador funcionar sem abrir janela
    options = Options()
    options.add_argument("--headless")  # roda sem abrir janela
    driver = webdriver.Chrome(options=options)


    # Acessa a página e aguardar elemento aparecer para a maquina

    driver.get(url)
    elemento = WebDriverWait(driver, 50).until(
        EC.visibility_of_element_located((By.XPATH, xpath)))


        
    # Pega o HTML renderizado do elemento escolhido e fecha a pagina
    html = elemento.get_attribute("outerHTML")
    driver.quit()

    # Processa com BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")

    
    # Remove scripts e estilos
    for tag in soup( [
        "script", "style", "noscript",      # código
        "header", "footer", "nav",           # estrutura da página
        "aside", "form", "button",           # elementos de UI
        "iframe", "figure", "figcaption",    # figuras
        "img", "svg", "video", "audio",      # mídia
        "meta", "link",                       # metadados
        "ads", "advertisement",]):             # anúncios
        tag.decompose()

    #PEGAR HIPERLINKS
    links = []

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()

        # Ignorar âncoras internas
        if href.startswith("http"):
            links.append(href)

    links=np.unique(links)


    #texto no estilo markdown
    texto=markdownify.markdownify(str(soup), heading_style="ATX")

    # Remove linhas que são só espaços ou caracteres especiais inúteis
    linhas = texto.splitlines()
    linhas_limpas = []
    for linha in linhas:
        stripped = linha.strip()
        # Descarta linhas com só símbolos repetidos (ex: "---", "***", "___")
        if re.fullmatch(r"[-_*=#]{3,}", stripped):
            continue
        # Descarta linhas com só espaços ou vazias consecutivas (mantém máx. 1)
        linhas_limpas.append(linha)

    texto = "\n".join(linhas_limpas)

    # Reduz múltiplas linhas em branco para no máximo duas
    texto = re.sub(r"\n{3,}", "\n\n", texto)

    # Remove espaços no fim de cada linha
    texto = re.sub(r"[ \t]+$", "", texto, flags=re.MULTILINE)

    # Remove links markdown vazios: []() ou [texto]()
    texto = re.sub(r"\[([^\]]*)\]\(\s*\)", r"\1", texto)

    # Remove imagens markdown: ![alt](url)
    texto = re.sub(r"!\[.*?\]\(.*?\)", "", texto)

    texto=texto.strip()

    #texto no estilo markdown
    texto = markdownify.markdownify(str(soup), heading_style="ATX")

    # Remove texto tachado: ~~texto~~ (remove tudo, inclusive o conteúdo)
    texto = re.sub(r"~~.*?~~", "", texto, flags=re.DOTALL)

    # Remove imagens markdown: ![alt](url)
    texto = re.sub(r"!\[.*?\]\(.*?\)", "", texto)

    # Remove links markdown vazios: []() ou [texto]()
    texto = re.sub(r"\[([^\]]*)\]\(\s*\)", r"\1", texto)

    # Remove espaços no fim de cada linha
    texto = re.sub(r"[ \t]+$", "", texto, flags=re.MULTILINE)

    # Processa linha a linha
    linhas = texto.splitlines()
    linhas_limpas = []
    linha_em_branco_anterior = False

    for linha in linhas:
        stripped = linha.strip()

        # Descarta linhas com só símbolos repetidos (ex: "---", "***", "___")
        if re.fullmatch(r"[-_*=#]{3,}", stripped):
            continue

        # Descarta linhas com um único caractere (ex: ".")
        if len(stripped) == 1:
            continue

        # Controla linhas em branco consecutivas — permite no máximo uma
        if stripped == "":
            if linha_em_branco_anterior:
                continue
            linha_em_branco_anterior = True
        else:
            linha_em_branco_anterior = False

        linhas_limpas.append(linha.rstrip())

    texto = "\n".join(linhas_limpas).strip()

    # Salva no arquivo
    with open(path_save, "w", encoding="utf-8") as f:
        f.write(texto)

    with open(path_save.replace('.md','.txt'), "w", encoding="utf-8") as f:
        f.write('\n'.join(links))
