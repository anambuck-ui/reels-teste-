"""Vídeo 20261201_114209: "A idade chegou" (dona de casa que nunca contribuiu, marido que já recebe).
Corta só o último pedido ("Mas se ficar alguma dúvida, deixe nos comentários..."), que repete o comentário."""
SRC = '/mnt/user-data/uploads/20261201_114209.mp4'
DESTAQUE = {6, 7, 31, 33, 43, 46, 57, 59, 102, 103, 120, 123, 141, 142, 143, 150, 157, 165, 166, 167, 177, 179, 202}
MAPA = {'ISS,': 'INSS,', 'ISS.': 'INSS.', 'previdencialista.': 'previdenciarista.', 'Bio': 'bio'}
CORRIGE_IDX = {104: 'se'}

# fim sem a repetição: "Um salário mínimo por mês do INSS. Se esse assunto te interessa, salva esse vídeo!
# Deixa nos comentários. Vai lá no link da bio que tem um simuladorzinho..." (corta o 2º e o 3º "Se esse assunto te interessa")
FIM_V2 = [(74.95, 79.10, 0), (79.35, 85.40, 1), (88.64, 90.85, 0), (93.48, 101.20, 1)]
PLACAS_FIM_V2 = [('salario.png', ('i', 165, -0.05), ('u', 171, 0.3)), ('salve.png', ('i', 172, -0.05), ('i', 185, -0.1)),
                 ('comente.png', ('i', 185, -0.05), ('i', 193, -0.1)), ('simulador.png', ('i', 193, -0.05), 'fim')]

VARS = {
    'r': {'manter': [(1.10, 24.30, 0), (24.95, 32.25, 1), (32.28, 44.05, 0), (44.20, 74.95, 1), (74.95, 79.10, 0),
                     (79.35, 85.40, 1), (85.50, 90.85, 0), (90.95, 101.20, 1)],
          'saida': 'idade_chegou.mp4',
          'placas': [('manchete.png', 0.0, ('u', 23, 0.3)), ('mentira.png', ('i', 46, -0.05), ('u', 46, 0.35)),
                     ('siga.png', ('i', 71, -0.05), ('u', 94, 0.3)),
                     ('marido.png', ('i', 116, -0.05), ('u', 153, 0.4)), ('salario.png', ('i', 165, -0.05), ('u', 171, 0.3)),
                     ('salve.png', ('i', 172, -0.05), ('u', 179, 0.3)), ('comente.png', ('i', 180, -0.05), ('u', 187, 0.3)),
                     ('simulador.png', ('i', 193, -0.05), 'fim')]},
    # ajuste fino (02/12, 17h30): a virada "Mentira!" saía aos 19 s e o tempo médio era 4 s.
    # Abre em "Você já tem 65 anos de idade, e acha que você não tem direito a nenhum benefício do INSS. Mentira!"
    # (corta "A idade chegou", "está cansada" e "porque você passou a vida inteira... contribuições do INSS";
    # a manchete continua dizendo "65 anos e nunca contribuiu pro INSS?"). O resto é igual ao 'r'.
    'curta': {'manter': [(3.16, 6.34, 0), (8.54, 14.47, 0), (24.90, 32.25, 1), (32.28, 44.05, 0), (44.20, 74.95, 1)] + FIM_V2,
              'corrige': {3: 'Você', 23: 'INSS?', 24: '', 185: 'Deixa', 193: 'Vai'},
              'saida': 'idade_chegou_abertura_curta.mp4',
              'placas': [('manchete.png', 0.0, ('i', 46, -0.1)), ('mentira.png', ('i', 46, -0.05), ('u', 46, 0.35)),
                         ('siga.png', ('i', 71, -0.05), ('u', 94, 0.3)),
                         ('marido.png', ('i', 116, -0.05), ('u', 153, 0.4))] + PLACAS_FIM_V2},
    # 02/12, 17h53: o Nygard pediu pra tirar a repetição do "Se esse assunto te interessa" (eram 3 seguidos no fim).
    # Fica só o primeiro: "Se esse assunto te interessa, salva esse vídeo! Deixa nos comentários. Vai lá no link da bio..."
    # Este é o reel normal que substitui o 'r' postado às 16h (o 'r' fica como registro).
    'r2': {'manter': [(1.10, 24.30, 0), (24.95, 32.25, 1), (32.28, 44.05, 0), (44.20, 74.95, 1)] + FIM_V2,
           'corrige': {185: 'Deixa', 193: 'Vai'},
           'saida': 'idade_chegou_v2.mp4',
           'placas': [('manchete.png', 0.0, ('u', 23, 0.3)), ('mentira.png', ('i', 46, -0.05), ('u', 46, 0.35)),
                      ('siga.png', ('i', 71, -0.05), ('u', 94, 0.3)),
                      ('marido.png', ('i', 116, -0.05), ('u', 153, 0.4))] + PLACAS_FIM_V2},
    # 02/12, 17h57: o Nygard arquivou o 'r' e pediu o certo com gancho mais forte. É o 'curta' (abre na pergunta,
    # "Mentira!" aos 7,7 s) com o fim sem repetição e a placa "PODE RECEBER 1 SALÁRIO MÍNIMO POR MÊS" logo depois
    # do "Mentira!", enquanto ela diz "você poderá ter direito de receber um benefício, sim".
    'r3': {'manter': [(3.16, 6.34, 0), (8.54, 14.47, 0), (24.90, 32.25, 1), (32.28, 44.05, 0), (44.20, 74.95, 1)] + FIM_V2,
           'corrige': {3: 'Você', 23: 'INSS?', 24: '', 185: 'Deixa', 193: 'Vai'},
           'saida': 'idade_chegou_v3.mp4',
           'placas': [('manchete.png', 0.0, ('i', 46, -0.1)), ('mentira.png', ('i', 46, -0.05), ('u', 46, 0.35)),
                      ('salario.png', ('i', 53, -0.05), ('u', 60, 0.3)),
                      ('siga.png', ('i', 71, -0.05), ('u', 94, 0.3)),
                      ('marido.png', ('i', 116, -0.05), ('u', 153, 0.4))] + PLACAS_FIM_V2},
    # 02/12 21h30: r3 com os cortes revistos no volume do áudio. Antes: o fim do "sim." e do "atualizado." perdia
    # um pedacinho na troca de zoom, o "deixa" começava com a sobra do "interessa" e o "comentários" terminava com o
    # "S" do "Se" seguinte. Agora: trocas de zoom contínuas nas pausas (32.337 e 44.237), "deixa" a partir do
    # fechamento do "d" (88.715) e o fim antes do "Se" (91.05).
    'r4': {'manter': [(3.16, 6.34, 0), (8.54, 14.45, 0), (24.90, 32.337, 1), (32.337, 44.237, 0), (44.237, 74.95, 1),
                      (74.95, 79.10, 0), (79.35, 85.40, 1), (88.715, 91.05, 0), (93.48, 101.20, 1)],
           'corrige': {3: 'Você', 23: 'INSS?', 24: '', 185: 'Deixa', 188: '', 193: 'Vai'},
           'tempos': {185: (88.74, 88.98)},
           'saida': 'idade_chegou_v4.mp4',
           'placas': [('manchete.png', 0.0, ('i', 46, -0.1)), ('mentira.png', ('i', 46, -0.05), ('u', 46, 0.35)),
                      ('salario.png', ('i', 53, -0.05), ('u', 60, 0.3)),
                      ('siga.png', ('i', 71, -0.05), ('u', 94, 0.3)),
                      ('marido.png', ('i', 116, -0.05), ('u', 153, 0.4))] + PLACAS_FIM_V2},
    # 03/12 9h34: teste A x B da chamada do simulador (pedido do Nygard). Mesmo gancho e mesma fala nos dois; só muda
    # onde entra "Vai lá no link da bio, que tem um simuladorzinho...". Nos dois sai o "vai lá no link da bio e" do
    # pedido pra seguir (37.57 / 39.60), pra não repetir "link da bio" e não mandar a pessoa ao simulador pra seguir.
    # O fim fica "Deixa nos comentários, se esse assunto te interessa, salva esse vídeo!" nos dois.
    'sim_inicio': {'manter': [(3.16, 6.34, 0), (8.54, 14.45, 0), (24.90, 32.337, 1), (93.48, 101.20, 0),
                              (32.337, 37.57, 1), (39.60, 44.237, 0), (44.237, 74.95, 1), (74.95, 79.10, 0),
                              (88.715, 91.05, 1), (79.35, 85.40, 0)],
                   'corrige': {3: 'Você', 23: 'INSS?', 24: '', 172: 'se', 185: 'Deixa', 187: 'comentários,', 188: '', 193: 'Vai'},
                   'tempos': {185: (88.74, 88.98), 61: (32.40, 32.50)},  # o "Meu" fica com o trecho da apresentação
                   'saida': 'teste_simulador_no_inicio.mp4',
                   'placas': [('manchete.png', 0.0, ('i', 46, -0.1)), ('mentira.png', ('i', 46, -0.05), ('u', 46, 0.35)),
                              ('salario.png', ('i', 53, -0.05), ('i', 193, -0.1)),
                              ('simulador.png', ('i', 193, -0.05), ('u', 208, 0.3)),
                              ('siga.png', ('i', 71, -0.05), ('u', 94, 0.3)),
                              ('marido.png', ('i', 116, -0.05), ('u', 153, 0.4)), ('salario.png', ('i', 165, -0.05), ('u', 171, 0.3)),
                              ('comente.png', ('i', 185, -0.05), ('i', 172, -0.1)), ('salve.png', ('i', 172, -0.05), 'fim')]},
    'sim_fim': {'manter': [(3.16, 6.34, 0), (8.54, 14.45, 0), (24.90, 32.337, 1), (32.337, 37.57, 0), (39.60, 44.237, 1),
                           (44.237, 74.95, 0), (74.95, 79.10, 1), (88.715, 91.05, 0), (79.35, 85.40, 1), (93.48, 101.20, 0)],
                'corrige': {3: 'Você', 23: 'INSS?', 24: '', 172: 'se', 185: 'Deixa', 187: 'comentários,', 188: '', 193: 'Vai'},
                'tempos': {185: (88.74, 88.98)},
                'saida': 'teste_simulador_no_fim.mp4',
                'placas': [('manchete.png', 0.0, ('i', 46, -0.1)), ('mentira.png', ('i', 46, -0.05), ('u', 46, 0.35)),
                           ('salario.png', ('i', 53, -0.05), ('u', 60, 0.3)),
                           ('siga.png', ('i', 71, -0.05), ('u', 94, 0.3)),
                           ('marido.png', ('i', 116, -0.05), ('u', 153, 0.4)), ('salario.png', ('i', 165, -0.05), ('u', 171, 0.3)),
                           ('comente.png', ('i', 185, -0.05), ('i', 172, -0.1)), ('salve.png', ('i', 172, -0.05), ('u', 179, 0.3)),
                           ('simulador.png', ('i', 193, -0.05), 'fim')]},
}


def fazer_placas(M, pasta):
    from PIL import Image, ImageDraw, ImageFont
    BRANCO, AMARELO = M.BRANCO, M.AMARELO
    pl = f'{pasta}/placas'
    linhas = [('65 ANOS E NUNCA', BRANCO), ('CONTRIBUIU', AMARELO), ('PRO INSS?', BRANCO)]
    tam = 88
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    while max(d.textlength(t, font=ImageFont.truetype(M.FONTES + '/Montserrat-Black.ttf', tam)) for t, _ in linhas) + 110 > 1010:
        tam -= 2
    M.caixa_manchete('BPC LOAS', linhas, f'{pl}/manchete.png', y_centro=1185, tam=tam)
    M.placa([('MENTIRA!', 'Black', 130, AMARELO)], f'{pl}/mentira.png')
    M.placa([('MARIDO JÁ RECEBE?', 'ExtraBold', 46, AMARELO), ('BENEFÍCIO DE ATÉ', 'Black', 66, BRANCO),
             ('1 SALÁRIO MÍNIMO', 'Black', 66, BRANCO)], f'{pl}/marido.png',
            rodape='e ele com 65 anos ou mais: fica fora da conta')
    M.placa([('PODE RECEBER', 'ExtraBold', 46, AMARELO), ('1 SALÁRIO', 'Black', 104, BRANCO),
             ('MÍNIMO POR MÊS', 'Black', 76, BRANCO)], f'{pl}/salario.png')
    M.placa([('NO LINK DA BIO', 'ExtraBold', 46, AMARELO), ('SIMULADOR', 'Black', 100, BRANCO),
             ('DO BPC', 'Black', 100, BRANCO)], f'{pl}/simulador.png')
    M.pilula('@anamarabuck', '+ Seguir', f'{pl}/siga.png')
    M.pilula('Salve pra não esquecer', 'Salvar', f'{pl}/salve.png')
    M.pilula('Deixe sua dúvida aqui', 'Comentar', f'{pl}/comente.png')
