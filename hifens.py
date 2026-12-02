import re
import sys
import pyphen
import os

def gerar_hifenizacao_definitiva(arquivo_entrada):
    # Dicionário do Pyphen
    dic = pyphen.Pyphen(lang='pt_BR')

    vogais = 'aeiouáàãâéêíóõôúü'
    regex_vogais = f'[{vogais}]'

    # Regex para detectar 2 ou mais vogais juntas
    regex_encontro = re.compile(f'{regex_vogais}{{2,}}')

    # Regex para extrair palavras
    regex_palavra = re.compile(r'\b[a-zA-ZÀ-ÖØ-öø-ÿ]+\b')

    # Leitura do arquivo
    try:
        with open(arquivo_entrada, 'r', encoding='utf-8') as f:
            texto = f.read()
    except FileNotFoundError:
        print(f"Erro: O arquivo '{arquivo_entrada}' não foi encontrado.")
        return set()

    # Limpeza TeX segura
    texto_limpo = re.sub(r'\\[a-zA-Z]+', ' ', texto)
    texto_limpo = texto_limpo.replace('{', ' ').replace('}', ' ')

    # Extração das palavras
    palavras_originais = set(regex_palavra.findall(texto_limpo))
    hifenizacoes_finais = set()

    for palavra in palavras_originais:
        palavra_lower = palavra.lower()

        # Filtra palavras relevantes
        if regex_encontro.search(palavra_lower) and len(palavra) > 3:

            # Hifeniza
            hifenizada_lower = dic.inserted(palavra_lower)

            # Remove hífens entre vogais
            padrao_remover = f'(?<={regex_vogais})-(?={regex_vogais})'
            hifenizada_custom_lower = re.sub(
                padrao_remover,
                '',
                hifenizada_lower
            )

            # Reconstrói capitalização
            resultado_final = []
            idx_original = 0

            for char in hifenizada_custom_lower:
                if char == '-':
                    resultado_final.append('-')
                else:
                    if idx_original < len(palavra):
                        if palavra[idx_original].isupper():
                            resultado_final.append(char.upper())
                        else:
                            resultado_final.append(char)
                        idx_original += 1
                    else:
                        resultado_final.append(char)

            palavra_final = "".join(resultado_final)

            # Adiciona resultado útil
            if palavra_final != palavra:
                hifenizacoes_finais.add(palavra_final)

            elif '-' not in hifenizada_custom_lower and '-' in hifenizada_lower:
                hifenizacoes_finais.add(palavra)

    print(f"[OK] {arquivo_entrada}: {len(hifenizacoes_finais)} palavras")

    return hifenizacoes_finais


def salvar_hifenizacoes(hifenizacoes, arquivo_saida="hyphenation.tex"):
    with open(arquivo_saida, "w", encoding="utf-8") as f:
        f.write("% Lista definitiva para evitar quebra de encontros vocálicos\n")
        f.write("\\hyphenation{\n")

        for p in sorted(hifenizacoes, key=str.lower):
            f.write(f"  {p}\n")

        f.write("}\n")

    print(f"\nArquivo gerado: {arquivo_saida}")
    print(f"Total de palavras únicas: {len(hifenizacoes)}")


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Uso correto:")
        print("  python script.py arquivo1.tex arquivo2.tex arquivo3.tex")
        sys.exit(1)

    arquivos = sys.argv[1:]

    todas_hifenizacoes = set()

    for arquivo in arquivos:
        print(f"Analisando: {arquivo}")
        resultado = gerar_hifenizacao_definitiva(arquivo)
        todas_hifenizacoes.update(resultado)

    salvar_hifenizacoes(todas_hifenizacoes)