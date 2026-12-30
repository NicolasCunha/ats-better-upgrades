# ATS Better Upgrades

Mod de American Truck Simulator que adiciona níveis de peças acima dos que o jogo oferece, para não ser preciso trocar de caminhão em busca de desempenho. Só usa marcas e peças que já existem no jogo.

O caminhão piloto é o **International LT**, o International novo mais barato da concessionária (US$ 118.855 no ATS 1.62.3.2).

## Peças

Há pelo menos uma peça nova em cada nível, do 1 ao 36. O conjunto final chega a cerca de 250 km/h com 36 t (estimativa, ainda não medida no jogo).

| Tipo | Jogo base | Com o mod |
|---|---|---|
| Cummins X15 Efficiency | 400, 450 e 500 hp | 425 hp |
| Cummins X15 Performance | até 565 hp | 605 a 1200 hp, em 9 níveis |
| International A26 | até 475 hp | 500, 525 e 575 hp |
| S13 Integrated Powertrain | até 515 hp | 565 e 615 hp |
| Transmissões Eaton e T14 | diferencial 2.64 a 3.55 | mais opções, até 2.15 (velocidade) e 3.91 (carga pesada) |
| Chassi | resistência do ar 3.0 | Stage 1, 2 e 3 de cada chassi, até 2.4 |
| Tanque | até 280 galões | 160 e 240 no chassi curto, 300 no médio e longo |
| Pneus | resistência 5.5, aderência 1.0 | 5 níveis, até resistência 3.5 e aderência 1.45 |

- Os chassis Stage também têm freio a disco, eixo dianteiro mais leve e suspensão mais firme.
- Os motores e transmissões mais fortes também têm freio motor maior e trocas mais rápidas.
- Os pneus aparecem em todos os caminhões, porque o jogo os guarda numa pasta comum.
- Nenhum arquivo original é substituído. Saias, tanques e para-barros do jogo ganham uma cópia que serve nos chassis Stage.

## Instalar

1. Rode `python build.py`, que gera `dist/better_upgrades.scs`.
2. Copie o arquivo para `Documentos\American Truck Simulator\mod` (a pasta aparece depois de abrir o jogo uma vez).
3. Ative o mod no Gerenciador de Mods.
4. Desligue o limitador de velocidade do caminhão nas opções de jogo. Ele trava em 65 mph.

## Desenvolver

As tabelas de peças ficam no começo de `build.py`. A pasta `mod/` é gerada: edite as tabelas e rode o script de novo.
