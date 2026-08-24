# Motor de Sincronização Distribuída com CRDT (PN-Counter)

Demonstração e Prova de Conceito (PoC) de consistência eventual em sistemas distribuídos sem necessidade de coordenação central ou locks pessimistas.

##  O Problema Resolvido
Em sistemas distribuídos de alta disponibilidade (Teorema CAP - AP), múltiplos servidores precisam aceitar escritas simultâneas sem estarem conectados o tempo todo. Soluções tradicionais como *Last Write Wins (LWW)* perdem dados por *clock skew* (desincronização de relógio). 

Este projeto utiliza **CRDTs (Conflict-free Replicated Data Types)** para garantir que múltiplos nós possam operar offline e convergir matematicamente para o mesmo estado final assim que a rede reconectar.

##  Conceitos Utilizados
- **PN-Counter (Positive-Negative Counter):** Estrutura idempotente, associativa e comutativa para rastrear incrementos e decrementos independentes por nó.
- **Strong Eventual Consistency (SEC):** Garantia de convergência de estado sem travamento de tabelas ou transações de duas fases (2PC).

##  Como Rodar

```bash
python main.py0

##  Propósito do Projeto

Este projeto foi desenvolvido como um estudo prático sobre Sistemas Distribuídos e Consistência Eventual. O objetivo foi implementar a estrutura matemática pura de um CRDT (PN-Counter) para entender como plataformas de grande escala (como Instagram e Figma) resolvem conflitos de dados sem coordenação central.1'