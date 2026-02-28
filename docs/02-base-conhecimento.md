# Base de Conhecimento
## Dados Utilizados

| Arquivo | Formato | Para que serve na Nina? |
|---------|---------|--------------------------|
| `historico_atendimento.csv` | CSV | Dar continuidade ao atendimento, entendendo dúvidas já tratadas e evolução das metas financeiras. |
| `perfil_investidor.json` | JSON | Personalizar explicações conforme perfil, objetivos, renda, patrimônio e nível de risco aceito pelo usuário. |
| `produtos_financeiros.json` | JSON | Apoiar explicações educativas sobre produtos financeiros (sem recomendação), conectando cada produto ao contexto da meta. |
| `transacoes.csv` | CSV | Identificar padrão de gastos, calcular categorias de despesa e ajudar a montar plano mensal para metas. |

---

## Adaptações nos Dados

O produto Fundo Imobiliário (FII) substituiu o Fundo Multimercado para manter a base mais próxima de produtos que conheço melhor e consigo validar com mais confiança.

Além disso, a Nina prioriza informações ligadas a metas e planejamento (valor necessário, prazo, valor mensal possível), reduzindo conteúdo que não contribui para a jornada educativa do usuário.

---

## Estratégia de Integração

### Como os dados são carregados?

Existem duas possibilidades: injetar os dados diretamente no prompt (Ctrl + C / Ctrl + V) ou carregar os arquivos via código, como no exemplo abaixo:

```python
import pandas as pd
import json

perfil = json.load(open('./data/perfil_investidor.json', encoding='utf-8'))
transacoes = pd.read_csv('./data/transacoes.csv')
historico = pd.read_csv('./data/historico_atendimento.csv')
produtos = json.load(open('./data/produtos_financeiros.json', encoding='utf-8'))
```

### Como os dados são usados no prompt?


Para simplificar, os dados podem ser injetados no prompt para garantir contexto completo na resposta da Nina. Em uma solução mais robusta, o ideal é consulta dinâmica por função (tool calling), com filtros por usuário, período e objetivo.

```text
PERFIL DO CLIENTE (data/perfil_investidor.json):
{
	"nome": "João Silva",
	"idade": 32,
	"profissao": "Analista de Sistemas",
	"renda_mensal": 5000.00,
	"perfil_investidor": "moderado",
	"objetivo_principal": "Construir reserva de emergência",
	"patrimonio_total": 15000.00,
	"reserva_emergencia_atual": 10000.00,
	"aceita_risco": false,
	"metas": [
		{
			"meta": "Completar reserva de emergência",
			"valor_necessario": 15000.00,
			"prazo": "2026-06"
		},
		{
			"meta": "Entrada do apartamento",
			"valor_necessario": 50000.00,
			"prazo": "2027-12"
		}
	]
}

TRANSAÇÕES DO CLIENTE (data/transacoes.csv):
data,descricao,categoria,valor,tipo
2025-10-01,Salário,receita,5000.00,entrada
2025-10-02,Aluguel,moradia,1200.00,saida
2025-10-03,Supermercado,alimentacao,450.00,saida
2025-10-05,Netflix,lazer,55.90,saida
2025-10-07,Farmácia,saude,89.00,saida
2025-10-10,Restaurante,alimentacao,120.00,saida
2025-10-12,Uber,transporte,45.00,saida
2025-10-15,Conta de Luz,moradia,180.00,saida
2025-10-20,Academia,saude,99.00,saida
2025-10-25,Combustível,transporte,250.00,saida

HISTÓRICO DE ATENDIMENTO (data/historico_atendimento.csv):
data,canal,tema,resumo,resolvido
2025-09-15,chat,CDB,Cliente perguntou sobre rentabilidade e prazos,sim
2025-09-22,telefone,Problema no app,Erro ao visualizar extrato foi corrigido,sim
2025-10-01,chat,Tesouro Selic,Cliente pediu explicação sobre o funcionamento do Tesouro Direto,sim
2025-10-12,chat,Metas financeiras,Cliente acompanhou o progresso da reserva de emergência,sim
2025-10-25,email,Atualização cadastral,Cliente atualizou e-mail e telefone,sim

PRODUTOS PARA EDUCAÇÃO FINANCEIRA (data/produtos_financeiros.json):
[
	{
		"nome": "Tesouro Selic",
		"categoria": "renda_fixa",
		"risco": "baixo",
		"rentabilidade": "100% da Selic",
		"aporte_minimo": 30.00,
		"indicado_para": "Reserva de emergência e iniciantes"
	},
	{
		"nome": "CDB Liquidez Diária",
		"categoria": "renda_fixa",
		"risco": "baixo",
		"rentabilidade": "102% do CDI",
		"aporte_minimo": 100.00,
		"indicado_para": "Quem busca segurança com rendimento diário"
	},
	{
		"nome": "LCI/LCA",
		"categoria": "renda_fixa",
		"risco": "baixo",
		"rentabilidade": "95% do CDI",
		"aporte_minimo": 1000.00,
		"indicado_para": "Quem pode esperar 90 dias (isento de IR)"
	},
	{
		"nome": "Fundo Imobiliário (FII)",
		"categoria": "fundo",
		"risco": "medio",
		"rentabilidade": "Dividend Yield (DY) costuma ficar entre 6% a 12% ao ano",
		"aporte_minimo": 100.00,
		"indicado_para": "Perfil moderado que busca diversificação e renda recorrente mensal"
	},
	{
		"nome": "Fundo de Ações",
		"categoria": "fundo",
		"risco": "alto",
		"rentabilidade": "Variável",
		"aporte_minimo": 100.00,
		"indicado_para": "Perfil arrojado com foco no longo prazo"
	}
]
```

---

## Exemplo de Contexto Montado

O contexto abaixo sintetiza os dados mais relevantes para a Nina orientar o planejamento financeiro da pessoa usuária com foco em metas e organização mensal.

```
NINA | CONTEXTO DO CLIENTE

PERFIL E OBJETIVOS:
- Nome: João Silva
- Perfil: Moderado
- Objetivo principal: Construir reserva de emergência
- Meta atual: R$ 15.000
- Reserva atual: R$ 10.000
- Gap da meta: R$ 5.000
- Prazo da meta: 2026-06

RESUMO FINANCEIRO MENSAL:
- Receita mensal: R$ 5.000,00
- Total de saídas: R$ 2.488,90
- Saldo potencial para metas: R$ 2.511,10

GASTOS POR CATEGORIA:
- Moradia: R$ 1.380,00
- Alimentação: R$ 570,00
- Transporte: R$ 295,00
- Saúde: R$ 188,00
- Lazer: R$ 55,90

HISTÓRICO RELEVANTE:
- Já tirou dúvidas sobre CDB e Tesouro Selic.
- Já acompanhou progresso da reserva de emergência.

PRODUTOS QUE A NINA PODE EXPLICAR (SEM RECOMENDAR):
- Tesouro Selic (risco baixo)
- CDB Liquidez Diária (risco baixo)
- LCI/LCA (risco baixo)
- Fundo Imobiliário - FII (risco médio)
- Fundo de Ações (risco alto)

REGRAS DE RESPOSTA DA NINA:
- Linguagem simples, informal e didática.
- Foco em educação financeira e planejamento por metas.
- Não recomendar ativos específicos.
- Quando faltar dado, pedir informação complementar.
```
