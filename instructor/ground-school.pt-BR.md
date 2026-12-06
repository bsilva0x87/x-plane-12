# Ground school: navegação de treinamento em Bacacheri (SBBI)

Missão: decolagem, subida, cruzeiro, descida e pouso, sempre saindo e voltando para Bacacheri, em um circuito RNAV de cerca de 110 milhas pelos Campos Gerais e pela Lapa. A mesma rota serve para Cessna 172SP, Cirrus SR22, King Air C90B e Citation X; muda o perfil de cada aeronave.

Este arquivo é lido em voz alta pelo comando `python3 instrutor.py aula <aeronave>`. Tabelas não são narradas: leia-as na tela.

## Objetivos da missão

Ao final desta aula, você deve conseguir planejar e voar um perfil completo: decolagem de uma pista de altitude elevada, subida na velocidade correta, nivelamento no nível planejado, navegação por fixos de GPS, cálculo do ponto de início de descida, entrada no circuito e pouso estabilizado.

Os critérios de avaliação são os de um cheque prático. Altitude dentro de cem pés. Velocidade dentro de dez nós. Proa dentro de dez graus. Aproximação estabilizada a quinhentos pés acima da pista: na velocidade de aproximação, com a configuração de pouso, e razão de descida menor que mil pés por minuto. Se não estiver estabilizado, a decisão correta é arremeter, e arremeter nunca é erro.

## O aeródromo de Bacacheri

Bacacheri fica ao norte de Curitiba, com elevação de três mil e cinquenta e sete pés. A pista é a um oito e três seis, com cerca de mil e quatrocentos metros. A cabeceira um oito tem trezentos metros deslocados, então quem pousa na um oito tem menos pista disponível.

Três mil pés de elevação significam altitude densidade alta, principalmente em dia quente. O avião acelera mais devagar, a corrida de decolagem fica mais longa e a razão de subida diminui. Nos motores a pistão, ajuste a mistura para máxima potência antes da decolagem.

A altitude de transição de Bacacheri é seis mil pés. Subindo acima dela, o altímetro vai para o ajuste padrão, mil e treze hectopascais, e passamos a falar em níveis de voo. Descendo, no nível de transição, voltamos para o QNH do aeródromo.

O aeroporto Afonso Pena fica a cerca de oito milhas ao sul. Na vida real, esta rota fica dentro da área de controle de Curitiba e exige plano de voo e autorização. Confira cartas, frequências e o circuito de tráfego no AISWEB e no ROTAER antes de voar no simulador com o realismo máximo.

| Item | Valor |
|---|---|
| Elevação | 3057 ft |
| Pistas | 18/36, ~1400 m (cabeceira 18 deslocada ~300 m) |
| Altitude de transição | 6000 ft |
| Circuito (pistão) | 4057 ft (1000 ft AGL) |
| Circuito (turbina/jato) | 4557 ft (1500 ft AGL) |
| Procedimentos no GPS | RNAV 18 e RNAV 36 (base de dados do X-Plane) |

## A rota

A rota sai de Bacacheri para noroeste, passa por KIBOG e UTGED, segue para oeste até RORIB e OGMAB, perto de Ponta Grossa, vira para o sul até GEMOD, cruza para leste até LOMIB, perto da Lapa, e volta pelo fixo LUPTA até Bacacheri.

Todos os pontos são fixos RNAV da base de dados do X-Plane. Não é preciso sintonizar VOR: carregue o plano de voo no GPS e acompanhe a navegação. Mesmo assim, treine a consciência situacional: saiba sempre qual é o próximo fixo, a proa e a distância.

O terreno entre Curitiba e Ponta Grossa sobe na Escarpa Devoniana, com pontos perto de quatro mil e duzentos pés. Não desça abaixo de cinco mil e quinhentos pés fora do circuito de Bacacheri.

Na vida real, a regra semicircular pede níveis pares para rumos entre cento e oitenta e trezentos e cinquenta e nove graus, e níveis ímpares entre zero e cento e setenta e nove. No simulador mantemos um único nível de cruzeiro para simplificar. Como exercício extra, troque para o nível ímpar na perna de GEMOD para LOMIB.

| Perna | Proa magnética | NM | Acumulado |
|---|---|---|---|
| SBBI → KIBOG | 318° | 5.2 | 5 |
| KIBOG → UTGED | 311° | 10.3 | 16 |
| UTGED → RORIB | 296° | 19.7 | 35 |
| RORIB → OGMAB | 290° | 8.5 | 44 |
| OGMAB → GEMOD | 193° | 17.0 | 61 |
| GEMOD → LOMIB | 128° | 26.5 | 87 |
| LOMIB → LUPTA | 049° | 10.3 | 98 |
| LUPTA → SBBI | 072° | 12.7 | 110 |

Proas calculadas com declinação de 21,5° W. Arquivos `.fms` em `Output/FMS plans`: `SBBI_C172`, `SBBI_SR22`, `SBBI_BE9L`, `SBBI_C750`.

## Decolagem

Antes de alinhar, faça o briefing de decolagem em voz alta: configuração, velocidades e o que fazer em caso de pane. O briefing existe para que a decisão já esteja tomada antes do problema acontecer.

Alinhe no eixo, confira a proa da bússola com a pista, aplique potência de forma suave e contínua. Confirme os instrumentos do motor e o velocímetro vivo. Mantenha a reta com os pedais: hélices e motores giram fortes nesta fase e o avião tende a guinar.

Na velocidade de rotação, puxe com suavidade até a atitude de subida. Com razão positiva no climb e no altímetro, recolha o trem, nas aeronaves com trem retrátil, e depois os flapes, na altura e velocidade previstas.

## Subida

A subida é voada por atitude e conferida pela velocidade. Se a velocidade está baixa, baixe o nariz; se está alta, levante. A potência fica fixa na potência de subida.

Use Vx para livrar obstáculos, Vy para ganhar altura mais rápido e a velocidade de subida de cruzeiro para ter melhor visibilidade e refrigeração do motor. No King Air, nunca fique abaixo da linha azul perto do solo. No Citation, respeite o limite de duzentos e cinquenta nós abaixo do nível cem.

Ao cruzar seis mil pés, ajuste o altímetro para padrão. Mil pés antes do nível, avise e prepare o nivelamento.

## Cruzeiro

Nivele antecipando cerca de dez por cento da razão de subida: subindo a quinhentos pés por minuto, comece a nivelar cinquenta pés antes. Mantenha a atitude, deixe a velocidade crescer, só então reduza para a potência de cruzeiro e compense o avião.

Faça o checklist de cruzeiro, empobreça a mistura nos motores a pistão e confira o combustível. A cada fixo, use os cinco T: tempo, turn, ou curva, twist, ou ajuste do curso, throttle, ou potência, e talk, ou comunicação.

O instrutor vai avisar um minuto antes de cada fixo, com a próxima proa, e vai cobrar se a altitude passar de cento e cinquenta pés de desvio.

## Planejamento de descida

A regra de três para um: para cada mil pés a perder, são três milhas de distância. Some algumas milhas para desacelerar e chegar na altitude de circuito antes do aeródromo.

A razão de descida para manter uma rampa de três graus é a velocidade no solo vezes cinco. A cem nós, quinhentos pés por minuto. A duzentos nós, mil pés por minuto.

Exemplo no Cessna: do nível zero meia cinco até quatro mil e cinquenta e sete pés são cerca de dois mil e quinhentos pés. Três vezes dois e meio dá sete milhas e meia, mais quatro de margem: comece a descer a cerca de doze milhas de Bacacheri.

Nos jatos, desacelerar leva tempo: reduza a velocidade antes do nível cem e use os freios aerodinâmicos se ficar alto. Avião alto e rápido na final é a principal causa de aproximação não estabilizada.

## Aproximação e circuito

A dez milhas de Bacacheri, faça o checklist de aproximação e decida a pista pelo vento. Você pode voar a aproximação RNAV um oito ou três seis carregada no GPS, ou entrar no circuito visual.

No circuito, entre na perna do vento a quarenta e cinco graus, na altitude de circuito. Través da cabeceira, reduza a potência e baixe o primeiro estágio de flape. Na perna base, continue a configuração. Na final, flape total e velocidade de aproximação, mirando um ponto fixo na pista.

O ponto de estabilização é quinhentos pés acima da pista. Se a velocidade, a configuração ou a razão de descida não estiverem corretas nesse ponto, arremeta.

## Pouso

Na final curta, mantenha o ponto de visada parado no para-brisa. Perto de dez a vinte pés, reduza a potência e arredonde, levantando o nariz aos poucos enquanto o avião perde velocidade. O toque ideal nos aviões de trem triciclo é sobre as rodas principais, com o nariz ainda alto.

Depois do toque, mantenha a reta com os pedais, baixe o nariz com suavidade e freie conforme necessário. No King Air, use o reverso das hélices; no Citation, os reversores e os freios aerodinâmicos.

O instrutor anuncia quinhentos, cem, cinquenta, trinta e dez pés, e mede a razão de descida no toque. Abaixo de duzentos pés por minuto é suave. Acima de seiscentos, pouso duro.

## Arremetida

Arremeter é uma manobra normal. Potência máxima, atitude de subida, flapes recolhidos por etapas, e, nas aeronaves com trem retrátil, positivo, trem em cima. Suba até a altitude de circuito e refaça a aproximação.

O instrutor reconhece a arremetida e o toque e arremetida, e recomeça as chamadas de altura na próxima aproximação. Use isso para treinar circuitos seguidos.

## Emergências: itens de memória

Pane de motor na corrida de decolagem: potência toda atrás, mantenha a reta, freios.

Pane logo após decolar, em monomotor: baixe o nariz imediatamente para manter a velocidade de planeio e pouse à frente, com no máximo trinta graus de curva. Não tente voltar para a pista em baixa altura. No Cirrus, acima de seiscentos pés e sem área de pouso, considere o paraquedas CAPS.

Pane de motor no bimotor ou no jato: antes de V1, abortar. Depois de V1, continue: mantenha a reta, rotação, trem em cima, identifique o motor inoperante, confirme e execute o procedimento. No King Air, embandeire a hélice e mantenha a linha azul.

Fogo, fumaça e outras panes: use o checklist da aeronave. Os checklists do 172 e do SR22 estão em Documentos, X-Plane Checklists.

## Fraseologia

Exemplos de fraseologia em português, para treinar em voz alta.

Antes de taxiar: Bacacheri Torre, PR-ABC, no pátio, solicito instruções de táxi para voo local, navegação pelos Campos Gerais, retorno a Bacacheri.

No ponto de espera: PR-ABC, ponto de espera da pista um oito, pronto para decolagem.

Na saída: PR-ABC, decolado, subindo para o nível zero meia cinco, direto KIBOG.

No retorno: Bacacheri Torre, PR-ABC, LUPTA, quatro mil e quinhentos pés, para pouso completo, com a informação.

No circuito: PR-ABC, perna do vento pista um oito. PR-ABC, na final, pista um oito.

## Como voar no X-Plane

Primeiro, abra o X-Plane e, em Flight Configuration, escolha a aeronave e Bacacheri, SBBI, na cabeceira da pista que vai usar. Para a primeira aula, use tempo claro e vento calmo.

Segundo, carregue o plano de voo. No G1000 do 172 e do SR22: aperte FPL no MFD e procure o catálogo de planos de voo, Flight Plan Catalog, com o botão FMS pequeno; selecione o arquivo e ative. No GPS do King Air: página FPL e o catálogo de planos. No FMS do Citation: na página de rota, digite o nome do arquivo no campo de rota da empresa, CO ROUTE. Se algum menu não aparecer igual, procure pelo nome do arquivo, por exemplo SBBI underline C172.

Terceiro, em um Terminal, rode o instrutor para a aeronave do voo. Ele espera o X-Plane, faz o briefing quando você alinhar e acompanha o voo até o debriefing.

Quarto, depois do corte dos motores, leia o debriefing salvo na pasta debriefs e compare com o voo anterior.
