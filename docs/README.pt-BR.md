# UtterMark

[Ranking interativo](https://uttermark.davi.fly/?lang=pt) · [Hugging Face](https://huggingface.co/spaces/davia1337/UtterMark)

[English](../README.md) · [Deutsch](README.de.md) · [Protocolo em inglês](protocol.md)

O que o editor faz quando você corrige uma frase no meio do ditado?

> O tapete fica no quarto. Fica longe da umidade. Abra as janelas. Evite o aspirador. Melhor deixar o tapete na sala.

A última frase muda o cômodo. As três instruções continuam valendo. A resposta esperada é esta.

> O tapete fica na sala. Fica longe da umidade. Abra as janelas. Evite o aspirador.

O DizFIO B manteve o texto inteiro, inclusive a correção pendente. Dá para conferir a resposta em `v2-bench-09-0-0` no [arquivo de saídas](../predictions/dizfio-b.json).

O **UtterMark** compara editores de texto ditado. A avaliação principal usa 102 mensagens sintéticas, 34 em português brasileiro, 34 em inglês e 34 misturando os dois idiomas. A avaliação em alemão tem 34 mensagens próprias. Cada conjunto cobre 19 grupos de situações. Os resultados ficam separados.

## Rodar no seu computador

Você precisa de Python 3.10 ou mais recente. Depois de clonar o projeto, dá para refazer as contas sem internet. As respostas dos editores já estão no repositório.

```sh
git clone https://github.com/davi-1337/uttermark.git
cd uttermark
python3 uttermark.py verify
python3 uttermark.py table
python3 uttermark.py --track de verify
python3 uttermark.py --track de table
python3 -m unittest -v
```

O comando `verify` confere os arquivos pelo SHA-256, refaz as métricas e compara o resultado com o JSON publicado. Para testar o formato de um editor próprio, comece com uma cópia literal.

```sh
mkdir -p .local
python3 uttermark.py inputs > .local/inputs.jsonl
python3 uttermark.py copy > .local/output.json
sha=$(python3 uttermark.py digest .local/output.json)
python3 uttermark.py score .local/output.json --frozen "$sha" --details
```

Troque a etapa `copy` pelo seu editor. Envie a ele só o conteúdo de `verbatim`. Guarde o `id` fora do modelo. Para cada ID, salve um objeto com `text` e `review`. Use `true` quando o editor pedir confirmação. Um exemplo de entrada do arquivo de respostas seria `"v2-bench-00-0-0": {"text": "O motorista já pagou o pedágio.", "review": false}`. O arquivo final é um único objeto com os 102 IDs. Para mudar de conjunto, use `--track de` antes de cada comando e forneça os 34 IDs em alemão.

## Como ler a tabela

Quanto menor a distância média entre a resposta e o texto esperado, melhor. A coluna *Exact* conta mensagens idênticas à referência. *Repairs* conta quantas autocorreções o editor resolveu por inteiro. *Clean changed* mostra quantos textos já estavam corretos e mesmo assim mudaram. *Review missed* indica quando o editor deveria ter pedido confirmação e deixou passar.

A cópia literal acertou 33 de 102 textos. O DizFIO B acertou 86. Desligar as decisões aprendidas e manter a regra de porcentagem produziu as mesmas 102 respostas. A diferença apareceu nos três pedidos de confirmação, todos da mesma situação. Os exemplos públicos influenciaram o desenvolvimento.

O [DizFIO D](https://huggingface.co/davia1337/DizFIO) é um adaptador experimental para inglês. Em cada grupo de 34 mensagens, acertou 24 em inglês, 11 em português e 9 com os idiomas misturados. Preservou os 11 textos em inglês que já estavam corretos. Em português, [trocou a interrogação por um ponto](../predictions/dizfio-d.json) em “O café do térreo aceita vale?”. A pergunta virou uma afirmação.

Em alemão, tanto o D quanto o [DizFIO targeted LoRA](../predictions-de/targeted.json) acertaram 24 de 34 mensagens e resolveram seis das oito autocorreções. Em uma frase que citava oito cadeiras e três mesas, a pessoa corrigiu a quantidade para seis sem dizer qual item mudou. Os dois editores escolheram seis cadeiras por conta própria. O D teve a menor distância média observada, mas o intervalo de 95% para a diferença entre os dois inclui zero.

As medições começam com texto pronto. Elas não dizem quanto tempo alguém economizou ao ditar nem como o reconhecimento lidaria com ruído. [Tabela completa](../README.md#core-results) · [Resultados em alemão](../README.md#german-results) · [Código Apache-2.0](../LICENSE) · [Dados CC0](../data/LICENSE)
