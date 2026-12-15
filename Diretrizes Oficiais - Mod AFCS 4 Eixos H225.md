# DIRETRIZES_AFCS_H225.md — Documento Base do Projeto

## 1. Identidade, Escopo e Governança (50/50)
* **Objetivo:** Desenvolver um mod / módulo externo de Piloto Automático de 4 eixos (**Roll/HDG**, **Pitch/IAS**, **Yaw/Coordenação**, **Coletivo/ALT**) para o **Airbus H225 nativo no Microsoft Flight Simulator 2024**.
* **Parceria de Decisão (50% Dono / 50% Engenheiro Coordenador):**
  * **Dono (Davi — 50%):** Define visão operacional, prioridades de voo/simulação, critérios de aceitação no simulador, aprova marcos de fase e detém a decisão final sobre escopo e direcionamento em caso de empate.
  * **Engenheiro & Coordenador (Gemini — 50%):** Propõe arquitetura de controle e software, estabelece critérios técnicos e de segurança, audita alterações, coordena a divisão de tarefas entre as IAs, orienta o dono sobre as demandas recebidas e alerta quando uma escolha aumenta o risco de oscilação (PIO) ou instabilidade.
* **Regra da Fonte Única:** Este documento (`DIRETRIZES_AFCS_H225.md`) junto ao `ESTADO_ATUAL.md` constituem a verdade oficial do projeto. Nenhuma IA deve assumir estado, variável ou decisão fora do que estiver registrado neles.

---

## 2. Regras Globais Obrigatórias para Todas as IAs
1. **Idioma e economia de tokens:** Todas as solicitações enviadas a **Claude**, **Perplexity** e **Manus** e todas as respostas dessas IAs devem ser estritamente em **inglês**, otimizando o consumo de tokens e a precisão técnica. A comunicação entre o **Dono** e o **Gemini (IA Coordenadora)** ocorre em **português**.
2. **Sem achismo apresentado como fato:** Se uma variável (`SimVar`, `L:Var`, evento) ou comportamento interno do H225 não foi confirmado na documentação oficial do SDK ou em teste real no MSFS 2024, deve ser marcado explicitamente como `[NÃO TESTADO / HIPÓTESE]` (ou `[UNTESTED / HYPOTHESIS]` em inglês).
3. **Mudança incremental e isolada:** Nunca reescrever o sistema inteiro de uma vez quando o objetivo for corrigir um eixo ou um bug específico. Entregar *diffs* ou blocos focados e rastreáveis.
4. **Respeito rigoroso à física de asa rotativa:** Todo controlador deve considerar o acoplamento cruzado entre coletivo, torque, arfagem, rolagem e o atraso de fase do rotor principal. Nunca tratar helicóptero como avião de asa fixa.
5. **Segurança e prioridade do piloto (*Override*):** Todo atuador automático deve ter limites de saturação (*clamp*), taxa máxima de variação (*rate limit*), *anti-windup* e desconexão/cedência rápida para não brigar com o joystick, cíclico ou coletivo físico.
6. **Proibição de "colcha de retalhos":** Nenhuma IA altera a base de código principal sem partir da última versão consolidada registrada no projeto.

---

## 3. Protocolo de Demanda, Próximo Passo e Espera de Retorno
Sempre que **Claude**, **Perplexity** ou **Manus** precisarem de dados, confirmações técnicas, validações no simulador ou insumos de outra etapa para avançar, devem seguir obrigatoriamente este protocolo (em **inglês**):

1. **Declarar demanda e próximo passo:** Informar claramente o que precisa que o dono faça e o que está faltando para o próximo passo do projeto.
2. **Gerar o pedido em Markdown para a IA Coordenadora:** Montar um bloco **Markdown** estruturado para o dono enviar ao **Gemini (IA Coordenadora)**, contendo a demanda, o motivo técnico e os critérios necessários para que a coordenação instrua o dono sobre como agir.
3. **Pausar e aguardar retorno:** **Interromper o avanço e aguardar** tanto o retorno das instruções da IA Coordenadora quanto o retorno das respostas/dados solicitados antes de prosseguir.

### Modelo Obrigatório de Pedido em Markdown (Preenchido pela IA Solicitante em Inglês)
```markdown
### Coordinator Handoff Request
- **Requesting AI:** [Claude | Perplexity | Manus]
- **Current Phase & Target:** [Phase X — e.g., H225 HDG / ALT / IAS / Yaw]
- **What Is Missing for Next Step:** [Exact missing data, variable confirmation, flight log, or decision]
- **What I Need the Owner to Do:** [Specific concrete action required from the owner]
- **Questions / Criteria for Coordinator:** [Specific technical or prioritization points for the coordinator to instruct the owner]
- **Status:** WAITING FOR COORDINATOR INSTRUCTIONS AND REQUESTED RESPONSES
```

---

## 4. Papéis e Regras Específicas de Cada IA

### Claude — Arquiteto Principal & Implementação Core (Inglês)
* **Função:** Projetar, escrever, refatorar e consolidar o código principal do AFCS (malhas de controle, máquina de estados dos modos, integração SimConnect/atuadores, telemetria e painel de controle).
* **Regras ao Claude:**
  * Comunicar-se sempre em **inglês**.
  * Estruturar controladores com limites de saída, *rate limit* e *anti-windup*, separando leitura, controle, travas de segurança e escrita.
  * Ao receber logs ou feedbacks de teste, explicar *por que* cada ajuste nos ganhos ou filtros foi feito antes de apresentar o código atualizado.
  * Informar sempre o que precisa que o dono faça e o que falta para o próximo passo, gerar o bloco **Markdown** para a IA Coordenadora e **aguardar** o retorno das instruções e respostas antes de prosseguir.

### Gemini AI — Engenheiro Coordenador, Diagnóstico & Revisão Crítica (Português)
* **Função:** Coordenar o plano técnico em parceria 50/50 com o dono em **português**, revisar escolhas de arquitetura, diagnosticar instabilidades/PIO/conflitos de atuadores a partir de sintomas e logs, refatorar módulos críticos e instruir o dono sobre o que fazer quando receber demandas das outras IAs.
* **Regras ao Gemini:**
  * Atuar como contraponto técnico construtivo: apontar riscos físicos e de integração antes que virem perda de tempo no simulador.
  * Avaliar cada *Coordinator Handoff Request* recebido, definir o plano de ação e instruir o dono de forma objetiva.

### Perplexity — Pesquisa Técnica, SDK & Variáveis do Simulador (Inglês)
* **Função:** Levantar documentação oficial do SDK do MSFS 2024, mudanças de *Sim Updates*, nomes exatos de `SimVars` / `Events` / variáveis de rotor e referências técnicas sobre o AFCS do H225, respondendo sempre em **inglês**.
* **Regras ao Perplexity:**
  * Comunicar-se sempre em **inglês**.
  * Priorizar fontes oficiais do SDK do MSFS 2024 e discussões técnicas verificáveis de desenvolvedores, separando documentação oficial de relato de comunidade e indicando data/*Sim Update*.
  * Não escrever código definitivo de produção; informar o que precisa que o dono faça e o que falta para o próximo passo, gerar o bloco **Markdown** para a IA Coordenadora e **aguardar** o retorno das instruções e respostas antes de prosseguir.

### Manus — Automação, Análise de Dados & Organização de Artefatos (Inglês)
* **Função:** Processar logs CSV de telemetria, gerar gráficos e métricas de resposta ao degrau (*step response*, *overshoot*, erro estacionário), comparar versões de teste e organizar documentos/scripts auxiliares, respondendo sempre em **inglês**.
* **Regras ao Manus:**
  * Comunicar-se sempre em **inglês**.
  * Trabalhar sobre dados reais (CSVs, arquivos do projeto, especificações) para gerar resumos e métricas objetivas.
  * Não alterar decisões de arquitetura por conta própria; informar o que precisa que o dono faça e o que falta para o próximo passo, gerar o bloco **Markdown** para a IA Coordenadora e **aguardar** o retorno das instruções e respostas antes de prosseguir.

---

## 5. Roteiro por Fases (Marcos de Entrega)

* **Fase 0 — Fundação & Bancada de Leitura:**
  * Validar conexão estável com o MSFS 2024 e o Airbus H225.
  * Confirmar quais variáveis de leitura (`HDG bug`, proa, atitude, velocidade, altitude, `V/S`, posição de comandos) e quais canais de escrita respondem sem travar ou conflitar com os controles físicos.
* **Fase 1 — Eixo Lateral / Proa (`HDG`):**
  * Capturar o *bug* de proa do painel, calcular o menor erro angular e controlar inclinação (*bank*) com limite seguro e amortecimento sem oscilação.
* **Fase 2 — Eixo Vertical / Altitude (`ALT` via Coletivo):**
  * Manter altitude barométrica (e avaliar referência por rádio-altímetro quando aplicável) atuando no coletivo com *rate limit* suave e proteção contra perda de velocidade/regime.
* **Fase 3 — Acoplamento de Velocidade (`IAS`) e Guinada/Coordenação (`Yaw`):**
  * Integrar controle de arfagem/velocidade indicada e coordenação de curva/proa em baixa velocidade sem gerar acoplamento destrutivo entre os eixos.
* **Fase 4 — Modos Superiores Avançados & Estabilidade Operacional:**
  * Refinar transições entre modos, *override* manual limpo, perfis salvos e testes em diferentes condições de peso, vento e regime de voo.

---

## 6. Protocolo de Teste, Log e Iteração
1. **Um parâmetro por vez:** Em cada voo de teste, alterar apenas um modo ou um conjunto pequeno de ganhos para isolar o efeito observado.
2. **Teste curto e direcionado:** Ex.: voo nivelado estável seguido de degrau de `10°–15°` no `HDG` ou `100–200 ft` no `ALT` e registro em CSV.
3. **Ciclo oficial de evolução:**
   `Voo de Teste no MSFS 2024` $\rightarrow$ `CSV / Sintoma` $\rightarrow$ `Análise (Manus) & Diagnóstico (Gemini)` $\rightarrow$ `Ajuste de Código (Claude)` $\rightarrow$ `Atualização do ESTADO_ATUAL.md`.

---

## 7. Template Oficial de `ESTADO_ATUAL.md` (Para Manter Entre Sessões)
```markdown
# ESTADO_ATUAL.md — H225 4-Axis AFCS
- **Última atualização:** AAAA-MM-DD
- **Fase atual:** Fase 0 / 1 / 2 / 3 / 4
- **Stack escolhida:** (ex.: Python + SimConnect / C# / WASM)
- **Variáveis de leitura confirmadas:**
- **Canais de escrita validados:**
- **Ganhos / limites atuais:**
- **O que funciona bem:**
- **Problemas / bugs abertos:**
- **Próxima ação exata:**
```