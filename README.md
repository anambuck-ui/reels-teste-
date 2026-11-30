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

Legendas na pasta `legendas/`.

## Reels normais

| Vídeo | Status |
| --- | --- |
| BPC - pode comprar carro e casa (26-11) | postado 26/11 16h (IG 18117314744171213, FB e TikTok) |
| BPC - prazo do CadUnico mudou de novo (30-11) | postado 30/11 16h56 (IG 17908874724353029, DgYNBR8C3uO; TikTok 16h58; FB 17h03) |

## Ferramentas

Pasta `ferramentas/`: os scripts que montam os vídeos, guardados aqui porque o computador da nuvem é reiniciado e perde o que não está no repositório.

- `transcrever_pk.py`: transcrição com tempo por palavra (Parakeet TDT v3, sherpa-onnx; o modelo baixa de github.com/k2-fsa/sherpa-onnx/releases, asr-models).
- `reel_3011/montar.py`: corte por tempo, pausas, 1,2x, legenda ASS, manchete, placas e capa do reel de 30/11. Fontes: Montserrat estática gerada da variável do sistema com fontTools.
