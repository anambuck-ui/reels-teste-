#!/usr/bin/env python3
"""Checagem da casa (Buck e Marin): roda depois do oab.py e pega o que ele deixa passar.
Uso: python3 checagem.py --canal anuncio|legenda|resposta|direct|google|googleads (--texto "..." | arquivo | -) [--json]
Saída: 0 OK, 1 REVISAR, 2 BLOQUEADO, 3 texto vazio (o mesmo contrato do oab.py)."""
import argparse, json, re, sys, unicodedata

BS = chr(92)
def rx(p):  # ~b ~d ~s ~w viram as classes do regex (assim o arquivo não leva barra invertida)
    for k in "bdsw":
        p = p.replace("~" + k, BS + k)
    return p

def sem_acento(t):
    t = unicodedata.normalize("NFKD", t)
    return "".join(c for c in t if not unicodedata.combining(c)).lower()

TODOS = {"anuncio", "legenda", "resposta", "direct", "google", "googleads"}
PUB = TODOS - {"direct"}
FONE = "[(]?~b~d{2}[)]?~s?9?~s?~d{4}[~s.-]?~d{4}~b|wa[.]me/~d+"

# id, nível, canais, padrão (no texto minúsculo e sem acento), exceto, motivo, base, troca
REGRAS = [
    ("numero-banido", "BLOQUEIA", TODOS, "9?9752[~s.-]?3161", None, "o (16) 99752-3161 foi banido", "regra da casa", "no direct, o (16) 97604-9128; fora dele, nenhum número"),
    ("telefone", "BLOQUEIA", PUB, FONE, "9752[~s.-]?3161", "telefone ou WhatsApp no texto é convite para contratar", "Prov. 205/2021, art. 3º, § 1º; regra da casa", "o botão do anúncio ou do post, ou o fecho da casa"),
    ("telefone-direct", "REVISAR", {"direct"}, FONE, "97604[~s.-]?9128|9752[~s.-]?3161", "no direct, só o WhatsApp da equipe", "regra da casa", "(16) 97604-9128"),
    ("email", "BLOQUEIA", PUB, "[~w.+-]+@[~w-]+[.][a-z.]+", None, "e-mail no texto é convite para contratar", "Prov. 205/2021, art. 3º, § 1º", "tire"),
    ("link", "REVISAR", PUB, "https?://|www[.]|[.]com[.]br|link na bio", None, "link no texto", "regra da casa: no Google e nas respostas, nunca", "tire, ou só o material educativo na legenda"),
    ("pagamento", "BLOQUEIA", PUB, "~bgratis~b|gratuit|sem custo|de graca|sem pagar|so paga|nao paga nada|nao cobra|desconto|parcelad|honorario", "inss nao cobra || nao cobra nada (pra|para) (dar entrada|pedir) || gratuito para o cidadao || (pedir|pedido)[^.]{0,30} e gratuit || e gratuito (pedir|dar entrada)", "preço, gratuidade ou forma de pagamento", "Prov. 205/2021, art. 3º, I", "tire: o modelo de cobrança nunca vai a texto público"),
    ("pagamento-direct", "REVISAR", {"direct"}, "~bgratis~b|gratuit|sem custo|de graca|so paga|nao paga nada|desconto|parcelad", None, "no direct, preço só no modelo da atendimento-direct e só se perguntaram", "Prov. 205/2021, art. 3º, I", "o modelo de preço da atendimento-direct"),
    ("convite", "BLOQUEIA", PUB, "cham[ae]r? (a gente |a equipe )?(no|pelo) (whats|zap|direct|privado|inbox)|~bfal[ae] (com a gente|conosco|com a equipe|com nossa equipe)|entr[ae] em contato|~blig(ue|a) (agora|ja|pra|para)|~bagend(a|e|ar|em)~s+(ja|agora|hoje|sua|seu|uma|o seu|a sua)|mand[ae] (uma )?mensagem", "meu inss || ~b135~b || canais oficiais || contatos deste perfil", "convite direto para contratar", "Prov. 205/2021, art. 3º, § 1º", "anúncio: 'clique em saiba mais para analisar seu caso'; fora dele: 'procure um advogado especialista'"),
    ("convite-pergunta", "REVISAR", PUB, "(quer|gostaria( de)?|precisa( de)?) (de )?ajuda|(quer|gostaria) que (a gente|eu|nos|a equipe)|posso te ajudar", None, "convite para contratar em forma de pergunta", "Prov. 205/2021, art. 3º, § 1º", "diga a regra; o convite é o da casa"),
    ("recurso", "REVISAR", TODOS, "~brecorra~b|nao desista|nao aceite|vamos recorrer|entre com (o )?recurso|entre na justica|processe|reverter (a|o) (negativa|corte)", "pag || ~bpix~b || taxa || golpe", "mandar recorrer incita o litígio administrativo", "Prov. 205/2021, art. 3º, § 1º", "'pedido negado tem recurso em até 30 dias, pelo Meu INSS' (informação, sem ordem)"),
    ("urgencia", "REVISAR", TODOS, "~burgente~b|ultimas vagas|vagas limitadas|~bso hoje~b|somente hoje|termina hoje|acaba hoje|~bcorra~b|nao perca|ultima chance|antes que (seja tarde|acabe)|agora mesmo", None, "urgência artificial", "Prov. 205/2021, art. 3º, IV; Código de Ética, art. 43, parágrafo único", "prazo oficial como fato, com a data e a fonte"),
    ("previsao", "REVISAR", TODOS, "vai (pra|para|passar (pra|para)|subir (pra|para)|ser de|ficar em) r[$]", None, "previsão dita como valor induz a erro", "Prov. 205/2021, art. 3º, II", "'previsto', até sair o decreto"),
    ("promessa", "BLOQUEIA", TODOS, "garantid|garantimos|garanto|garantia de (aprova|resultado|sucesso|receber|beneficio)|com certeza (vai|voce)|~b100 ?%|sem erro|voce tem direito|voce vai receber|vai ser aprovad|aprovacao certa", None, "promessa de resultado", "Prov. 205/2021, art. 6º", "'pode receber, se...', com a regra inteira"),
    ("promessa-dinheiro", "BLOQUEIA", PUB, "~breceba~b[^.]{0,20}r[$]|atrasados de r[$]|~bganhe~b[^.]{0,20}r[$]", None, "promessa de dinheiro a quem vê (a Meta pede aviso; a OAB proíbe)", "Prov. 205/2021, art. 6º; Meta, garantias e promessas de dinheiro", "'o BPC é de um salário mínimo por mês (Lei 8.742/93, art. 20)'"),
    ("rapidez", "REVISAR", PUB, "rapidinho|em poucos dias|sem demora|mais rapido", "meu inss || aplicativo || ~bapp~b || ~b135~b || agencia", "promessa de rapidez", "Prov. 205/2021, art. 6º", "tire o prazo"),
    ("autoengrandecimento", "BLOQUEIA", PUB, "~d[~d.]*~s*(mil )?(clientes|familias|pessoas|beneficios|casos|processos)~s+(atendid|ajudad|aprovad|conquistad|ganh)|~bnota ~d|~d,~d estrelas|~b5 estrelas|melhor escritorio|(o|a) melhor (escritorio|advogad|equipe|atendimento)|somos (os|as) melhores|numero 1~b|~b(somos|sou)~s+(a |uma )?referencia~b|referencia em (bpc|loas|previdenc|inss|direito)", None, "volume, nota ou comparação como argumento", "Prov. 205/2021, art. 3º, IV", "tire"),
    ("especialista", "REVISAR", {"anuncio", "legenda", "google", "googleads"}, "~b(somos|sou|escritorio|equipe|time|advogadas?|dra[.]?)~b[^.]{0,40}especialista", None, "'especialista' só sobre quem tem o título, na área do título", "Prov. 205/2021, art. 3º, III", "'atua em'; 'procure um advogado especialista' pode"),
    ("dados", "BLOQUEIA", PUB, "(manda|mande|envie|envia|informe|informa|passa|passe|digite|coloque|deixe|comente|escreva)[^.?!:;]{0,25}(~bcpf~b|numero do beneficio|~bnb~b|~bsenha~b)", "<~b(nunca|nao|ninguem|jamais)~b[^.?!:;]*$", "pedir dado pessoal em texto público", "Meta, violações de privacidade; LGPD", "tire"),
    ("dados-direct", "REVISAR", {"direct"}, "(manda|mande|envie|envia|informe|informa|passa|passe|me (manda|passa))[^.?!:;]{0,25}(~bcpf~b|numero do beneficio|~bnb~b|~bsenha~b|~blaudo|documento|carta do inss|foto)", "whats || zap || 9128 || <~b(nunca|nao|ninguem|jamais)~b[^.?!:;]*$", "o direct não pede CPF, número do benefício, senha, laudo ou documento", "regra da atendimento-direct", "deixe para o WhatsApp da equipe"),
    ("cara-de-governo", "REVISAR", {"anuncio", "legenda", "google", "googleads"}, "inss informa|comunicado oficial|governo (federal )?(informa|libera|anuncia)|oficial do inss|site oficial do governo", None, "parecer comunicado do governo induz a erro", "Prov. 205/2021, art. 3º, II; Meta, práticas enganosas (a conferir)", "fale como a Dra. Ana, com a fonte"),
    ("atributo", "BLOQUEIA", {"anuncio"}, "~b(seu|sua|teu|tua)~s+(bpc|loas|beneficio|aposentadoria|renda|salario|filh[oa]|mae|pai|marido|esposa|familiar|laudo|doenca|deficiencia|cadunico|cad unico|bolsa familia)|~b(voce|vc|tu)~s+(que~s+)?(tem|e|esta|recebe|ganha|sofreu|ficou|vive|precisa|cuida|ja recebe|nao recebe)~b[^.?!]{0,40}~b(~d{2} anos|idos[oa]|aposentad|deficien|autis|doen|sequela|acidente|renda|pobre|desempregad|endividad|negativad|bolsa familia|bpc|loas|cadunico|beneficio)", None, "a Meta não deixa afirmar nem insinuar idade, deficiência, saúde, família ou situação financeira de quem vê", "Meta, atributos pessoais", "terceira pessoa: 'quem tem 65 anos ou mais...'"),
    ("atributo-pergunta", "REVISAR", {"anuncio"}, "(negad[oa]|renda baixa|baixa renda|deficien|autis|doenca|sequela|acidente|idos[oa]|aposentad|65 anos)[^.?!]{0,40}[?]", "<~bquem~b[^.?!]*$", "pergunta sobre atributo de quem vê, mesmo sem 'você', reprova na Meta", "Meta, atributos pessoais", "afirme a regra em terceira pessoa"),
    ("tema-social", "REVISAR", {"anuncio"}, "~b(presidente|ministr[oa]|deputad[oa]|senador|vereador|prefeit[oa]|governador|lula|bolsonaro|partido|eleica|eleitor|votar|projeto de lei|medida provisoria)~b|~bpl ~d|o governo (quer|vai|cortou)|injust|cobre (o|seu)", None, "político, eleição ou opinião sobre lei faz o anúncio virar tema social: precisa de autorização e do 'Pago por'", "Meta, temas sociais, eleições ou política", "fale só da regra e do serviço"),
    ("lei-na-tela", "AVISO", {"anuncio"}, "(ta|esta|agora e) (na )?lei|~blei ~d|~bdecreto ~d", None, "citar lei tira a exceção de serviço da Meta: se o anúncio cair como tema social, o motivo provável é este", "Meta, temas sociais (anúncio de serviço com chamada)", "mantenha a chamada para o serviço; nada de opinião sobre a lei"),
    ("medo", "REVISAR", {"anuncio", "legenda", "google", "googleads"}, "vai cortar|cortar (o )?seu|vai perder|perder (o )?seu|bloque(ar|io) do (seu )?beneficio", None, "tática de medo", "Meta, conteúdo sensacionalista; Prov. 205/2021, art. 3º, II", "o fato, com a data e a fonte, sem ameaça"),
    ("furar-a-fila", "AVISO", {"anuncio"}, "fura(r)? a fila", None, "liberada nas falas do orgânico (04/11/2026); no anúncio, a confirmar com a Dra. Ana (o oab.py bloqueia)", "decisão da casa", "confirme antes de anunciar"),
    ("servico-do-governo", "BLOQUEIA", {"googleads"}, "~b(pe(ca|dir|dimos)|solicit(e|ar|amos)|requer(a|er|emos)|d(e|ar|amos) entrada)~b[^.]{0,30}~b(bpc|loas|beneficio|aposentadoria|auxilio)|~bfa(ca|zemos|zer) (o |seu |o seu )?(pedido|requerimento)~b|agendamento (no|do) inss|~bcredenciad[oa]s? (do|no|pelo) inss|parceir[oa]s? do inss", "data de entrada", "anunciar a obtenção do benefício é serviço do governo: o Google só deixa quem tem autorização do governo", "Google Ads, Outras empresas restritas: Documentos e serviços do governo (atualizada em 05/10/2026)", "o serviço do escritório: 'advocacia previdenciária', 'análise do seu caso'"),
    ("google-governo", "REVISAR", {"googleads"}, "~boficial~b|~bgov[.]br~b|~bgoverno~b|orgao publico", None, "anúncio com cara de site do governo: o Google põe 'Não é um site do governo' ou restringe", "Google Ads, Documentos e serviços do governo", "diga quem anuncia: 'Buck e Marin Advogados', 'Dra. Ana Mara Buck, OAB/SP 144.691'"),
    ("meu-inss", "REVISAR", {"googleads"}, "meu inss|~b135~b", None, "o canal do INSS no anúncio parece oferta do serviço do governo", "Google Ads, Documentos e serviços do governo", "deixe o Meu INSS para o post e a legenda"),
    ("exclamacao-titulo", "BLOQUEIA", {"googleads"}, "^ *t:.*!", None, "o Google não aceita ponto de exclamação no título", "Google Ads, regras editoriais", "tire o '!'"),
    ("pontuacao-repetida", "BLOQUEIA", {"googleads"}, "[!?]{2,}|[.]{4,}", None, "pontuação repetida é recusada pelo Google", "Google Ads, regras editoriais", "uma pontuação só"),
]
PESO = {"BLOQUEIA": 2, "REVISAR": 1, "AVISO": 0}

def desculpado(t, m, exceto):
    """exceto: padrões separados por ' || '. Com '<' na frente, olha só antes do achado, na mesma frase."""
    if not exceto:
        return False
    for e in exceto.split(" || "):
        if e.startswith("<"):
            if re.search(rx(e[1:]), t[max(0, m.start() - 80): m.start()]):
                return True
        elif re.search(rx(e), t[max(0, m.start() - 40): m.end() + 25]):
            return True
    return False

LIMITES = {"t": (30, "título"), "d": (90, "descrição"), "c": (15, "caminho do link"), "s": (25, "texto de sitelink"), "f": (25, "frase de destaque")}
SIGLAS = {"BPC", "LOAS", "INSS", "OAB", "CPF", "SUS", "CADÚNICO", "CADUNICO", "LGPD"}

def checar_linhas(texto):
    """Google Ads: uma peça por linha, com T:, D:, C:, S: ou F: na frente. Mede o tamanho e a caixa alta."""
    achados = []
    for linha in texto.splitlines():
        m = re.match(rx("~s*([tdcsfTDCSF]):~s*(.*)$"), linha)
        if not m:
            continue
        tipo, conteudo = m.group(1).lower(), m.group(2).strip()
        limite, nome = LIMITES[tipo]
        if len(conteudo) > limite:
            achados.append({"id": "tamanho", "nivel": "BLOQUEIA", "achado": conteudo, "trecho": conteudo,
                            "motivo": f"{nome} com {len(conteudo)} caracteres (o Google aceita até {limite})",
                            "base": "Google Ads, limites do anúncio responsivo e dos recursos", "troca": "encurte"})
        for p in re.findall(rx("~b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{4,}~b"), conteudo):
            if p not in SIGLAS:
                achados.append({"id": "caixa-alta", "nivel": "REVISAR", "achado": p, "trecho": conteudo,
                                "motivo": "palavra toda em maiúscula: o Google recusa o uso excessivo",
                                "base": "Google Ads, regras editoriais", "troca": "só a inicial maiúscula, fora as siglas"})
                break
    return achados

def checar(texto, canal):
    t = sem_acento(texto)
    achados = []
    for rid, nivel, canais, padrao, exceto, motivo, base, troca in REGRAS:
        if canal not in canais:
            continue
        for m in re.finditer(rx(padrao), t, flags=re.MULTILINE):
            if desculpado(t, m, exceto):
                continue
            achados.append({"id": rid, "nivel": nivel, "achado": texto[m.start():m.end()],
                            "trecho": texto[max(0, m.start() - 32): m.end() + 32].strip(),
                            "motivo": motivo, "base": base, "troca": troca})
            break
    if canal == "googleads":
        achados += checar_linhas(texto)
    n = {k: sum(1 for a in achados if a["nivel"] == k) for k in PESO}
    veredito = "BLOQUEADO" if n["BLOQUEIA"] else ("REVISAR" if n["REVISAR"] else "OK")
    achados.sort(key=lambda a: -PESO[a["nivel"]])
    return {"veredito": veredito, "bloqueia": n["BLOQUEIA"], "revisar": n["REVISAR"], "aviso": n["AVISO"], "achados": achados}

def main():
    p = argparse.ArgumentParser(description="Checagem da casa, depois do oab.py")
    p.add_argument("arquivo", nargs="?", help="arquivo com o texto, ou - para a entrada padrão")
    p.add_argument("--texto")
    p.add_argument("--canal", required=True, choices=sorted(TODOS))
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.texto is not None:
        texto = a.texto
    elif a.arquivo == "-":
        texto = sys.stdin.read()
    elif a.arquivo:
        texto = open(a.arquivo, encoding="utf-8").read()
    else:
        texto = ""
    if not texto.strip():
        print("texto vazio")
        sys.exit(3)
    r = checar(texto, a.canal)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        cab = f"CHECAGEM DA CASA ({a.canal}) · {r['bloqueia']} bloqueio(s) · {r['revisar']} para revisar"
        print(cab + (f" · {r['aviso']} em aviso" if r["aviso"] else ""))
        for x in r["achados"]:
            print(f"  {x['nivel']:<8} {x['id']}: '{x['achado']}'")
            print(f"           {x['motivo']}. Base: {x['base']}. Troca: {x['troca']}.")
        print(f"VEREDITO {r['veredito']}")
        print("Filtro de apoio: a palavra final é da advogada que assina.")
    sys.exit({"OK": 0, "REVISAR": 1, "BLOQUEADO": 2}[r["veredito"]])

if __name__ == "__main__":
    main()
