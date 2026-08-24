#  PN-Counter CRDT — Consistência Eventual & Algoritmos Distribuídos

##  Propósito do Projeto

Este projeto tem como propósito demonstrar a implementação prática de algoritmos de consistência eventual para arquiteturas distribuídas de alta disponibilidade. O objetivo é prover uma solução robusta para sincronização de contadores descentralizados sem dependência de locks centrais, garantindo baixa latência de escrita, operação offline e tolerância a falhas ou partições de rede (CAP Theorem - AP).

---

##  Problema Resolvido

Em arquiteturas distribuídas com múltiplos nós operando de forma assíncrona (como réplicas de bancos de dados, editores colaborativos e sistemas de métricas em tempo real), a sincronização tradicional usando locks gera gargalos e falhas quando há queda de conectividade.

O **PN-Counter (Positive-Negative Counter)** resolve isso garantindo:
- **Operação Offline Local:** Incrementos e decrementos ocorrem instantaneamente no nó local.
- **Convergência Forte:** Quando os nós se conectam e realizam a fusão (*merge*), todos chegam exatamente ao mesmo valor final.
- **Propriedades Matemáticas do Merge:**
  - **Comutativa:** `A.merge(B) == B.merge(A)` (a ordem do recebimento de pacotes não altera o resultado).
  - **Associativa:** `(A.merge(B)).merge(C) == A.merge(B.merge(C))` (agrupamentos de fusão não geram inconsistência).
  - **Idempotente:** `A.merge(A) == A` (duplicação de pacotes de rede não corrompe os dados).

---

##  Arquitetura do Projeto

```text
crdt-contador-distribuido/
├── main.py            # Implementação da classe PNCounter e simulação de nós
├── test_main.py       # Suíte de testes automatizados com pytest
├── requirements.txt   # Dependências do projeto
└── .gitignore         # Exclusão de arquivos temporários e caches

 Suíte de Testes Automatizados
O projeto conta com testes de unidade cobrindo operações locais, convergência distribuída e idempotência contra pacotes duplicados.

Executando os Testes
Instale as dependências:

Bash
python -m pip install -r requirements.txt
Execute o pytest:

Bash
python -m pytest
 Como Executar a Demonstração
Para rodar a simulação interativa de fusão de nós em tempo de execução:

Bash
python main.py