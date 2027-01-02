# ATS Better Upgrades

Mod de American Truck Simulator que adiciona níveis de peças acima dos que o jogo oferece, para não ser preciso trocar de caminhão em busca de desempenho. Só usa marcas e peças que já existem no jogo.

Funciona nos 18 caminhões que as concessionárias do jogo vendem, novos ou usados. O Volvo VNR Electric fica de fora: ele só aparece em trabalhos rápidos.

## Peças

Cada caminhão tem pelo menos uma peça nova em cada nível, do 1 ao 36. O conjunto final chega a cerca de 250 km/h com 36 t (estimativa, ainda não medida no jogo).

| International LT | Jogo base | Com o mod |
|---|---|---|
| Cummins X15 Efficiency | 400, 450 e 500 hp | 425 hp |
| Cummins X15 Performance | até 565 hp | 605 a 1200 hp, em 9 níveis |
| International A26 | até 475 hp | 500, 525 e 575 hp |
| S13 Integrated Powertrain | até 515 hp | 565 e 615 hp |
| Transmissões Eaton e T14 | diferencial 2.64 a 3.55 | até 2.15 (velocidade) e 3.91 (carga pesada) |
| Tanque | até 280 galões | 160 e 240 no chassi curto, 300 no médio e longo |

| Volvo VNL 2025 | Jogo base | Com o mod |
|---|---|---|
| Volvo D13 TC | até 500 hp | 440 a 1200 hp, em 12 níveis |
| I-Shift | diferencial 2.17 a 2.79 | até 2.05 (velocidade) e 3.08 (carga pesada) |
| Tanque | até 275 galões | 200 e 240 (day cab), 225 e 260 (médio), 300 (longo) |

| Outros caminhões | Motores do mod | Diferencial mais longo | Tanque separado |
|---|---|---|---|
| Freightliner Cascadia 2019 | Detroit DD13 430 a 480, Detroit DD15 530 a 580, Detroit DD16 650 a 1200 hp | 2.05 | não |
| Freightliner Cascadia 2024 | Detroit DD13 440 a 480, Detroit DD15 530 a 1200 hp | 2.05 | não |
| International 9900i | Cummins ISX15 475 a 1200 hp | 2.15 | até 300 galões |
| International LoneStar | Cummins ISX15 475 a 575, Cummins X15 Performance 625 a 1200 hp | 2.05 | não |
| Kenworth T680 | Paccar MX-13 480 a 565, Cummins ISX15 625 a 1200 hp | 2.15 | não |
| Kenworth T680 2022 | Paccar MX-13 470 a 1200, Cummins X15 Productivity 650 a 1200 hp | 2.05 | até 300 galões |
| Kenworth W900 | Paccar MX-13 480 a 530, Cummins ISX15 575 a 625, Caterpillar C15 650 a 1200 hp | 2.15 | até 260 galões |
| Mack Anthem | Mack MP7 425, Mack MP8 475 a 1200 hp | 2.05 | não |
| Mack Pinnacle | Mack MP8 430 a 1200 hp | 2.05 | até 300 galões |
| Peterbilt 389 | Paccar MX-13 480 a 530, Cummins ISX15 575 a 625, Caterpillar C15 650 a 1200 hp | 2.15 | não |
| Peterbilt 579 | Paccar MX-13 480 a 565, Cummins ISX15 625 a 1200 hp | 2.15 | não |
| Volvo VNL | Volvo D13 455 a 540, Volvo D16 625 a 1200 hp | 2.05 | não |
| Volvo VNL 2018 | Volvo D13 475 a 1200, Cummins X15 Performance 605 a 1200 hp | 2.05 | até 300 galões |
| Western Star 49X | Detroit DD13 430 a 480, Detroit DD15 530 a 580, Detroit DD16 650 a 1200 hp | 2.05 | não |
| Western Star 5700XE | Detroit DD13 430 a 480, Detroit DD15 530 a 580, Detroit DD16 650 a 1200 hp | 2.05 | até 300 galões |
| Western Star 57X | Detroit DD13 430 a 480, Detroit DD15 530 a 580, Detroit DD16 650 a 1200 hp | 2.05 | até 300 galões |

Onde não há tanque separado, ele faz parte do chassi e fica com a capacidade do jogo.

| Todos | Jogo base | Com o mod |
|---|---|---|
| Chassi | resistência do ar 3.0 | Stage 1, 2 e 3 de cada chassi, até 2.4 |
| Pneus | resistência 5.5, aderência 1.0 | 5 níveis, até resistência 3.5 e aderência 1.45 |

- Os chassis Stage também têm freio a disco, eixo dianteiro mais leve e suspensão mais firme.
- Os motores e transmissões mais fortes também têm freio motor maior e trocas mais rápidas.
- Os pneus aparecem em todos os caminhões, porque o jogo os guarda numa pasta comum.
- Cada transmissão do mod mostra na oficina a velocidade da última marcha a 2000 rpm. É o teto dela com qualquer motor: a caixa direta de fábrica com diferencial 2.85 para em 83 mph, mesmo com 1200 hp.
- No Western Star 49X, as 6 cabines do jogo são substituídas por elas mesmas mais os chassis Stage. Nos outros caminhões nenhum arquivo original é substituído.
- As peças da DLC W900 Tuning presas ao chassi não servem nos chassis Stage do W900. Copiá-las daria conteúdo pago a quem não tem a DLC.
- As peças do jogo que só servem em certos chassis (saias, tanques, escapamentos) ganham uma cópia que serve nos chassis Stage.

## Instalar

1. Rode `python build.py`, que gera `dist/better_upgrades.scs`.
2. Copie o arquivo para `Documentos\American Truck Simulator\mod` (a pasta aparece depois de abrir o jogo uma vez).
3. Ative o mod no Gerenciador de Mods.
4. Desligue o limitador de velocidade do caminhão nas opções de jogo. Ele trava em 65 mph.

## Desenvolver

- `trucks/<caminhão>.py`: tabelas de upgrades de cada caminhão.
- `trucks/common.py`: escadas de motores e transmissões que vários caminhões usam.
- `trucks/stock/`: resumo das peças de fábrica, gerado pelas ferramentas abaixo.
- `build.py`: gera `mod/` e o pacote. Falha se algum nível ficar sem peça nova.

Para incluir outro caminhão, ou atualizar um depois de uma versão nova do jogo:

```
python tools/scs.py "<pasta do jogo>/dlc_volvo_vnl2025.scs" extraido
python tools/import_truck.py volvo.vnl2025 extraido
```

Depois crie a tabela dele em `trucks/` e inclua o módulo em `TRUCKS`, no `build.py`. A pasta extraída contém arquivos da SCS e não deve ir para o repositório.
