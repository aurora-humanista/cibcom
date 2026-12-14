# Quanto depende da escolha dos parâmetros?

Definimos este ensaio exploratório **após** observar os primeiros resultados do confronto principal. Para medir o quanto o resultado depende dos parâmetros iniciais, cada arranjo recebeu o mesmo número de opções. Os dados de treino e avaliação são separados das 13.336 trajetórias do [protocolo principal](PROTOCOLO.md).

## Regras da busca

Testar separadamente Cibcom, mercado protegido e firmas com venda pública voluntária. Fixar o teto em 90% da dotação e o horizonte em 900 dias. Em cada um, combinar três parcelas da verba adicional repartidas por pessoa (35%, 65% e 100%), dois ganhos mensais de ajuste da quantidade (0,25 e 0,50) e dois ritmos do preço de balcão (0,001 e 0,003). As doze políticas incluem o ponto de partida. Em todos os casos, o rendimento e os meios de pagamento seguem o próprio arranjo. O poder público escolhe a redistribuição. Uma firma continua escolhendo os lotes adicionais pelo retorno previsto.

Por arranjo, treinar 12 regras × 8 ambientes × 4 sequências de 90101 a 90104. Ponderar igualmente os oito ambientes e as quatro sequências. Selecionar uma regra para os oito ambientes em conjunto. Não observar nenhum dado do concorrente. Entre as políticas com déficit médio dos mínimos até 3%, capacidade média final de pelo menos 1,05 e sem saldo fiscal negativo médio além da tolerância numérica, escolher a maior cobertura média. Em caso de empate, escolher maior cobertura no primeiro quinto, depois menor custo por cesta e, por fim, menor código da regra em ordem alfabética. Se nenhuma regra atender aos critérios, mostrar a maior cobertura observada com o aviso “fora dos limites”. Essas restrições são ilustrativas e não expressam um consenso social.

Fixar as três escolhas em arquivo antes do teste. Repetir a regra de partida e a escolhida nas sequências de 90201 a 90216 em todos os oito ambientes. Publicar a comparação mesmo quando a regra treinada piorar. Se coincidir com a partida, a repetição é um controle de identidade. São 1.152 execuções para escolha e 768 para avaliação. A unidade da incerteza continua sendo cada uma das 16 sequências de avaliação, com média sobre os ambientes e 4.000 reamostragens pareadas. A incerteza do treinamento fica fora desses intervalos.

As variações de demanda e descobertas são novas, mas os tipos de choque e seus calendários já são conhecidos pelo pesquisador. Essa é uma verificação de generalização dentro do modelo. Ainda faltam outros ambientes, uma equipe independente, calibração dos parâmetros e medições de campo.
