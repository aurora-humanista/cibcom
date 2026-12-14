# Protocolo de comparação prospectiva

Versão 2, organizada sobre os registros de 13 de dezembro de 2026. As regras, os tetos e os sorteios foram fixados antes das decisões simuladas. O conjunto de comparações desta edição foi delimitado após a execução. As tabelas e faixas simultâneas foram recalculadas para esse conjunto. Não houve pré-registro externo. [Plano legível por máquina](dados/protocolo.json) · [Desenho das trajetórias](ensaios.py).

## Pergunta

Como mudam o atendimento, o esforço e a capacidade de produzir amanhã quando variamos a informação das unidades, a difusão de processos e os direitos sobre o produto? Uma vantagem atribuída à coordenação deve sobreviver a um mercado protegido que também possa adotar práticas do Cibcom.

Os pilotos de desenvolvimento usaram a série 891xx. Neles corrigimos lances que prometiam vendas acima da cotação, retiramos um socorro automático a empresas e permitimos que as famílias usassem a reserva diante de uma queda na renda. Um piloto longo favoreceu um reajuste lento dos preços de balcão. Adotamos 0,001 por dia como referência comum e variamos o parâmetro nos testes. Não otimizamos separadamente todas as regras de cada sistema. A grade de avaliação começa em 89201.

## O que fica decidido antes de cada rodada

A unidade básica é uma economia com uma regra, um teto, uma sequência aleatória e um ambiente. O programa não recebe a trajetória da outra economia. Os números aleatórios de preferência e de oportunidades técnicas são comuns. Os choques estruturais têm calendário fixo e ficam fora das funções de decisão até o dia relevante. Nenhum lance ou encomenda tem como entrada o atendimento futuro ou a necessidade calculada pelo avaliador.

| Bloco | Trajetórias | Decisão antecipada |
| --- | ---: | --- |
| Principal | 7.680 | 10 arranjos × 8 ambientes × 4 tetos × 24 sequências. Horizonte de 900 dias. |
| Mecanismos | 1.792 | 28 configurações × 4 ambientes × 16 sequências. Inclui as oito combinações de um fatorial completo. |
| Propriedade | 960 | 30 regras × 2 ambientes × 16 sequências. Alterar propriedade, poupança, compra de participações, distribuição e remuneração. |
| Direitos | 864 | 36 regras × 2 ambientes × 12 sequências. Testar perfis e calendários comuns, incluindo a retirada da parcela igual. |
| Custos | 1.300 | 65 regras × 2 ambientes × 10 sequências. Custos, erros, registro das filas, reserva, aprendizado e velocidade de preços. |
| Calendário | 240 | 15 regras × 2 ambientes × 8 sequências. Revisão diária, a cada 10 ou 30 dias, durante 450 dias. |
| Longo prazo | 500 | 25 regras × 2 ambientes × 10 sequências. Pesquisa comum ou por retorno previsto. Horizonte de 3.600 dias. |

Os tetos do bloco principal são 85%, 90%, 95% e 100% da dotação. O corte de leitura é 90%, comum aos demais blocos. Os oito ambientes representam ausência de choque estrutural, interrupção logística, safra ruim, mudança de preferência, inovação sob escassez, choque combinado, erro de previsão e interrupções repetidas. A média dá o mesmo peso a cada ambiente. Esses pesos não representam frequências observadas.

No confronto principal, comparar o Cibcom com o leilão protegido, firmas com venda pública voluntária, as duas versões de informação restrita a preços e um mercado protegido com rede e técnicas abertas. Em quatro regras adicionais a mesma dotação nominal é anunciada para cada grupo antes de a simulação começar. O saldo do garantidor será informado. Essa comparação mecânica pode exigir financiamento.

## Medidas e comparações

- Calcular a cobertura da cesta completa por pessoa e no primeiro quinto da distribuição inicial de remunerações, o déficit médio dos 11 mínimos nesse quinto entre os dias 180 e 239, o acesso aos demais 58 bens, o trabalho por cesta coberta com correção por estoques e busca, e a capacidade física final. São as seis medidas principais. Apresentar também horas brutas, saldos, pior janela, grupos, adoção e renda.
- Confrontar o Cibcom com cada mercado pelo mesmo teto. Calcular a diferença em cada sequência, primeiro dentro do ambiente e depois sobre a média dos ambientes da mesma sequência. Reamostrar 4.000 vezes as sequências inteiras, com gerador 131226. Publicar intervalos percentis pontuais de 95%. Para as seis medidas principais dos cinco confrontos em quatro tetos, calcular também uma faixa simultânea de 95% com o máximo absoluto dos desvios bootstrap padronizados. As faixas descrevem o ruído de simulação sob premissas fixas.
- No fatorial do leilão, trocar registros locais por rede, cinco dias por comunicação no mesmo dia e licença por abertura das técnicas. Em cada troca, tirar a média das quatro diferenças mantendo as outras duas escolhas. Medir também interações por diferenças de diferenças. Os demais contrastes são diagnósticos exploratórios.
- Na interrupção, registrar separadamente dia da perda, mensagem, revisão, primeira encomenda diferente nos bens afetados e primeiro vencimento diferente. Para as duas últimas medidas, confrontar depois da execução a trajetória sem interrupção com a interrompida, usando a mesma sequência. Ausência de mudança até o fim fica registrada como −1.
- Mostrar cobertura mínima de 80%, 82%, 84%, 86%, 88% e 90%, combinada com limites de déficit de 1%, 3% e 5% e capacidade mínima de 0, 1,05 e 1,15. Calcular o menor esforço médio observado que satisfaz cada conjunto na grade de tetos. Não extrapolar, nem atribuir a alguém a capacidade de escolher retrospectivamente o teto certo a cada choque. Publicar também comparações em faixas comuns de esforço por interpolação identificada.
- Medir separadamente a parcela da renda de propriedade, a parte paga à conta de 1% sem remuneração do trabalho, as retiradas físicas, os depósitos, a participação societária antes e depois e uma estimativa parcial de patrimônio. Para examinar “maioria”, verificar se cada parcela supera 50% e se já superava esse limiar na abertura.

Para cada arranjo incluído, conservar todas as sequências e todos os ambientes previstos. A execução deve parar diante de saldo físico inconsistente, orçamento familiar ultrapassado ou quebra de conservação monetária. Os resultados favoráveis e desfavoráveis entram nas mesmas tabelas. Não há pesos de bem-estar ou limites socialmente acordados que autorizem uma declaração automática de superioridade geral.
