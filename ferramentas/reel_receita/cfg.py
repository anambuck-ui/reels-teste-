"""Vídeo 20261130_104012: alerta pra quem recebe BPC (conta e cartão emprestados).
Pedido do Nygard em 04/12 16h10: "pode editar e me manda pra eu aprovar". Ficam fora os 2 trechos sem fonte oficial:
"a Receita Federal está em cima dos CPF ... com o que você declarou no CadÚnico" (26,8 a 52,7 s) e
"toda e qualquer movimentação ... a Receita vai mandar uma notificação ... o seu benefício poderá ser suspenso" (95,7 a 129,5 s).
Cortes conferidos no volume (silêncio entre as palavras)."""
SRC = '/mnt/user-data/uploads/20261130_104012.mp4'
DESTAQUE = {1, 6, 7, 14, 15, 27, 30, 44, 95, 98, 99, 111, 113, 119, 122, 129, 132, 152, 164, 166, 168, 240, 244}
MAPA = {'Loas.': 'LOAS.', 'receita.': 'Receita.'}

PLACAS = [('manchete.png', 0.0, ('u', 25, 0.3)),
          ('siga.png', ('i', 26, -0.05), ('u', 51, 0.3)),
          ('um.png', ('i', 114, -0.05), ('u', 159, 0.3)),
          ('dois.png', ('i', 160, -0.05), ('u', 179, 0.3)),
          ('compartilhe.png', ('i', 240, -0.05), 'fim')]
VARS = {
    'v1': {'manter': [(0.50, 13.27, 0), (14.50, 26.10, 1), (52.90, 73.85, 0), (73.85, 95.50, 1), (129.75, 143.70, 0)],
           'placas': PLACAS, 'saida': 'receita_v1.mp4'},
}


def fazer_placas(M, pasta):
    BRANCO, AMARELO = M.BRANCO, M.AMARELO
    M.caixa_manchete('BPC LOAS', [('PARE DE FAZER', BRANCO), ('ESSAS 2 COISAS', AMARELO)],
                     f'{pasta}/placas/manchete.png', y_centro=1185, tam=86)
    M.placa([('1º CUIDADO', 'ExtraBold', 46, AMARELO), ('NÃO EMPRESTE', 'Black', 78, BRANCO),
             ('A SUA CONTA', 'Black', 78, BRANCO), ('PRO PIX DOS OUTROS', 'Black', 64, BRANCO)], f'{pasta}/placas/um.png')
    M.placa([('2º CUIDADO', 'ExtraBold', 46, AMARELO), ('NÃO EMPRESTE', 'Black', 78, BRANCO),
             ('O SEU CARTÃO', 'Black', 78, BRANCO), ('DE CRÉDITO', 'Black', 78, BRANCO)], f'{pasta}/placas/dois.png')
    M.pilula('@anamarabuck', '+ Seguir', f'{pasta}/placas/siga.png')
    M.pilula('Manda pra quem precisa', 'Enviar', f'{pasta}/placas/compartilhe.png')
