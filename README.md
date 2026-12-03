# Arquivo dos reels e reels teste (@anamarabuck.adv)

Cópia de todos os vídeos finais e das legendas. Atualizado em 25/11/2026.

| Vídeo | Status |
|---|---|
| INSS CRAS SUS pelo CPF - com logos (24-11) | postado 24/11 16h28 (viral: 217 mil em 25/11) |
| BPC dezembro - só 2 finais antes do Natal (25-11) | postado 25/11 16h00 (IG, TikTok, Facebook) |
| Teste A - jornal 4 datas (23-11) | pronto, não postado |
| Teste E - 4 datas legenda nova (24-11) | reel teste no ar desde 24/11 20h35 |
| Teste C - tela dividida 13º (25-11) | reel teste no ar desde 25/11 8h41 |
| Teste B - legenda em caixa CadÚnico 2027 (25-11) | reel teste no ar desde 25/11 13h24 |
| Teste F - jornal golpe do 13º 23s (25-11) | postado 26/11 10h45 (reel teste, media 18416789344092672) |
| Variação 10 - Casa A x Casa B 9s (24-11) | postado 25/11 21h41 (reel teste, media 18217237129362085) |
| Teste I - CPF postinho legenda amarela (26-11) | reel teste no ar desde 26/11 17h30 (media 18118441112031002) |
| Variação 11 - 5 situações 10s (24-11) | em espera (depois da leitura do Casa A×B) |
| Variações 1 a 9 e Dúvidas 1 a 4 (24-11) | em espera: são da gravação do CPF, só depois que o reel esfriar |

| Teste K - dúvida BPC suspenso 18s (26-11) | pronto e hospedado, aguardando ok (30/11) |
| Teste M - dúvida INSS CRAS SUS 25s (26-11) | pronto e hospedado, aguardando ok (30/11) |
| Teste N - dúvida postinho 26s (26-11) | pronto e hospedado, aguardando ok (30/11) |
| Tabela - Quem entra na conta, baião (30-11) | pronto, aguardando ok (o baião foi refeito; o Nygard precisa ouvir) |
| Tabela - BPC de dezembro que dia cai, trilha 124 (30-11) | pronto, aguardando ok |
| Tabela - Precisa ou não precisa, baião (30-11) | pronto, aguardando ok (baião refeito) |
| Prazo CadUnico - variação A 36s (30-11) | pronto, aguardando ok |
| Prazo CadUnico - variação B 17s (30-11) | pronto, aguardando ok |
| Prazo CadUnico - variação C placa 9s (30-11) | pronto, aguardando ok |

Legendas na pasta `legendas/` (as dos testes de 30/11 em `legendas/testes_3011/`).

## Reels normais

| Vídeo | Status |
| --- | --- |
| BPC - pode comprar carro e casa (26-11) | postado 26/11 16h (IG 18117314744171213, FB e TikTok) |
| BPC - prazo do CadUnico mudou de novo (30-11) | postado 30/11 16h56 (IG 17908874724353029, DgYNBR8C3uO; TikTok 16h58; FB 17h03) |

## Ferramentas

Pasta `ferramentas/`: os scripts que montam os vídeos, guardados aqui porque o computador da nuvem é reiniciado e perde o que não está no repositório.

- `transcrever_pk.py`: transcrição com tempo por palavra (Parakeet TDT v3, sherpa-onnx; o modelo baixa de github.com/k2-fsa/sherpa-onnx/releases, asr-models).
- `tabelas_3011/tabela.py`: reel de tabela de 9 s sem fala (rosto no círculo, fundo desfocado, título, linhas com veredito, faixa de siga). Modelos: `vf` (linha + veredito), `cal` (calendário em duas colunas) e `ab` (antes x agora). Trilhas na mesma pasta: `baiao_9s.wav` (refeito) e `trilha_b_9s.wav` (a de 124 bpm, original).
- `musica_baiao.py`: o baião de 116 bpm refeito em 30/11 a partir da análise do reel de 14/11 (o arquivo original se perdeu).
- `reel_3011/variar.py`: variações do reel de 30/11 com trechos fora de ordem (A 36 s, B 17 s).
- `checagem/checagem.py` e `checagem/checar.py`: a checagem da casa e o script que roda oab.py, checagem e detectar.py numa lista de textos.
- `reel_3011/montar.py`: corte por tempo, pausas, 1,2x, legenda ASS, manchete, placas e capa do reel de 30/11. Fontes: Montserrat estática gerada da variável do sistema com fontTools.

## 02/12/2026
| Vídeo | Situação |
| --- | --- |
| BPC - prazo de análise 90 dias em 2027 (reel normal) | postado 02/12 às 19h31 no Instagram (DgdooncouxH), 19h34 no TikTok e em seguida no Facebook; com a placa final da carta de exigência (30 dias); cortado o trecho dos atrasados (sem fonte) e o "corre" |
| A idade chegou (reel normal) | postado 02/12 16h e arquivado pelo Nygard às 17h57: repetia 3 vezes "Se esse assunto te interessa" no fim e o gancho estava fraco (com 1h20: 248 views, 49% não seguidores, tempo médio 4 s; a virada "Mentira!" aos 19 s) |
| A idade chegou v3 (reel normal, repostado) | postado 02/12 18h07 no lugar do arquivado: abre em "Você já tem 65 anos de idade e acha que não tem direito a nenhum benefício do INSS? Mentira!" (virada aos 7,7 s), placa "Pode receber 1 salário mínimo por mês" logo depois, e o fim com um "Se esse assunto te interessa" só; 65 s; mesma legenda |
| A idade chegou - abertura curta 70 s (reel teste, ajuste fino) | não postado: a abertura virou o v3 (reel normal); abre em "Você já tem 65 anos de idade e acha que não tem direito a nenhum benefício do INSS? Mentira!" (virada aos 7,7 s); mesma legenda do reel normal (`legendas/0212/idade_chegou.txt`) |
| Dezembro chegou - com / sem apresentação (teste da apresentação) | prontos, aguardando ok |
| Filho casado - V1, V2, V3 (começos diferentes) | V3 postado como teste 02/12 13h16: 200 views em 4 h, tempo médio 6 s de 41 (abertura técnica, "núcleo familiar"); V1 e V2 prontos, aguardando ok |

Ferramenta nova: `ferramentas/reel_kit/reel_kit.py` (editor genérico com cfg.py por vídeo; exemplos em `ferramentas/reel_kit/cfg/`).

### 02/12, 21h30: revisão dos cortes (pedido do Nygard: "cortou algumas palavras no meio de algumas frases")
Os cortes marcados à mão seguiam o tempo da transcrição, que erra até 0,2 s, e alguns caíram dentro da fala. Todos os 7 vídeos do dia foram refeitos com os cortes no silêncio medido no áudio (ferramentas/auditoria/auditar_cortes.py confere o volume em cada emenda) e transcritos inteiros depois. Nas trocas de zoom sem corte, o reel_kit não faz mais fade (o volume afundava no meio da palavra). Os corrigidos estão em `corrigidos_0212/`; os que foram ao ar com os cortes ruins: Prazo 90 dias (IG, TikTok e Facebook, 19h31), A idade chegou v3 (IG, 18h07) e Filho casado V3 (teste, 13h16).

## 03/12/2026
### Teste A x B da chamada do simulador (pedido do Nygard, 9h34: "a chamada do simulador no começo e no final pra ver o que muda")
Dois pares, cada par com o mesmo gancho e a mesma fala; só muda onde entra a fala do simulador (logo depois do gancho ou no fim). Em `reels_teste/teste_simulador_0312/`.
| Par | Começo | Fim |
| --- | --- | --- |
| A idade chegou (base: corrigido de 02/12) | simulador aos 14 s | simulador aos 57 s |
| Dezembro chegou, sem apresentação | simulador aos 18 s | simulador aos 40 s (é o "sem" corrigido) |
No A idade chegou, os dois saem sem o "vai lá no link da bio e" do pedido pra seguir (ficou "se você ainda não me segue, começa a me seguir"), pra não repetir "link da bio" nem mandar a pessoa ao simulador pra seguir. Situação: o par do A idade chegou foi postado como reel teste em 03/12 às 9h52, as duas versões juntas (começo: media id 17886504903535230; fim: media id 17980617972175055); leituras às 11h55 e em 04/12 às 9h55. O par do Dezembro aguarda o ok.
### Filho casado V2 pra reel normal (03/12, 20h30)
Pedido do Nygard: "precisamos postar um vídeo bom, veja algum pronto com nota acima de 80". Nota de gancho (ig-reel/gancho.py) dos prontos: Filho casado V2 77,8 FORTE ("Você, sendo casado, não entra neste cálculo da renda per capita"); BPC dezembro 2 finais 65,2; Tabela precisa 63,2; Tabela dezembro 47,6 (mas foi o melhor teste: 26 mil); Tabela quem entra 47,0; Teste A 44,4; Filho casado V1 40,8; Dezembro chegou 37,8; Teste N 20,3. Nenhum acima de 80. O V2 saiu sem o "Se sua mãe é maior de 65 anos de idade e ela mora com você e você é casado ou vive em uma união estável" (regra da casa: "65 anos ou mais"); 51 s.

Situação: o Filho casado V2 foi postado como reel normal em 03/12 às 20h40 no Instagram (DggVbKMu3-y), às 20h44 no TikTok e logo depois no Facebook, depois da revisão completa (cortes no silêncio, fala inteira transcrita, legenda na tela, placas e legenda do post com oab.py OK, checagem OK e nota humana 80,9).
