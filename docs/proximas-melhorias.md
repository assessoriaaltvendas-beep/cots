# Melhorias do site de reservas

## 📋 Próximo patch (acumulando)
Quando a usuária disser **"Vamos subir o patch note"**: implementar tudo desta lista de uma vez, testar, entregar e passar o passo a passo de publicação (SQL no Supabase → GitHub → Vercel).

Base atual: **v15** (01/12/2026).

### Pedidos anotados
(nenhum pendente)

### Lembretes
- **Refazer com a v10:** manual do dentista, cartaz e apresentação. As telas mudaram (cores, espaçamento) e a calculadora saiu da área do dentista (o cartaz e o manual ainda citam a calculadora para dentistas).
- Manual do dentista (11 páginas, A4 retrato), cartaz A4 e apresentação (24 páginas, paisagem e retrato): gerados em 21/10 com a v9. Fontes em `ferramentas/materiais/`. Se mudar preço, prazo, contato ou tela, regerar.
- Receitas/atestados: o CRO da Dra. Thalia precisa ser cadastrado em Ajustes → Receitas e atestados (ainda não informado).

### Ideias para depois (sugerir quando fizer sentido; só implementar com aprovação)
- Assinatura digital automática de receita/atestado (certificado ICP-Brasil A1 importado no aparelho, PAdES no navegador). Aguardando a Dra. decidir o tipo de certificado (A1, nuvem ou token).
- Calculadora: mais itens (ex.: dexametasona, nimesulida, cefalexina para tratamento), sempre conferidos na bula.
- Mensagens de push/e-mail ainda dizem "a Dra. Thalia cancelou/confirmou" mesmo quando outro administrador fez a ação; trocar por texto neutro.
- Taxa automática por falta (hoje a falta é só registrada; a reserva já fica cobrada).
- Envio da receita/atestado direto pelo WhatsApp.
- Versão do manual otimizada para celular (páginas estreitas, letra maior).

## Histórico
### v15 (01/12/2026)
- Dentistas podem começar o aluguel na **meia hora** (ex.: 13h30 às 14h30), pedido da usuária. Sempre em horas inteiras (mínimo 1 hora, nada de só 30 min) e com o mesmo preço por hora. Começando na meia hora vai até o limite de horas avulsas (3h); períodos e diária continuam na hora cheia.
- Nova reserva (área do dentista): seletor "Hora cheia / Meia hora" acima da grade de horários. O painel da Dra. continua reservando e bloqueando em horas cheias.
- Banco (bloco v15 do `schema.sql`): cada vaga da agenda vale meia hora (`slots.metade`); reservas novas têm `meia`, `ini` e `fim`; `reservar(..., p_meia)`. Reservas, bloqueios, planos e consultas antigas viram as duas metades da hora (nada muda de horário). Consultas dos pacientes passam a ocupar só as meias horas que usam. E-mails, lembretes, notificações e agenda (.ics) mostram "13h30".
- **Publicar o SQL antes do site** (o site novo manda `p_meia`).
- Cache `thalia-v13`. Testes: banco `test15.sql` (novo, compare com `out15.txt`), `test9.sql` igual ao `out9.txt` (só a contagem de vagas de consulta passou de 1 para 2) e atualização de um banco com reservas no formato antigo; navegador `e2e15_meia_hora.py` (novo), e2e10, e2e10_visual, e2e11_seguranca e r9: 0 falhas. Tela mudou: Nova reserva do dentista (refazer o manual no chat).

### v14 (27/11/2026)
- Efeitos na área interna (a usuária escolheu 2 a 6 do modelo `docs/modelos/interno.html`, ideias do 21st.dev; o "ingresso" ficou de fora):
  - Borda dourada girando no cartão "Sua próxima reserva" quando é hoje, amanhã ou está em andamento.
  - Anel dourado de ocupação no indicador "Horas no mês" do Resumo (no celular vira uma barrinha).
  - Dente que se desenha ao carregar e nas mensagens de lista vazia.
  - Linha dourada no aviso "Desfazer" mostrando o tempo acabando.
  - Bolinha pulsando na linha do "agora" da Agenda.
- Correção: botão "Próximas / Histórico" de Minhas reservas estava empilhado no celular.
- Cache `thalia-v12`. Testes e2e10, e2e11_seguranca e e2e10_visual: 0 falhas. Telas mudaram pouco (Início do dentista, Resumo).

### v13.1 (27/11/2026)
- Fundo do topo sem o tom amarelo (pedido da usuária): a mancha dourada virou rosé (vinho no tema escuro). Cache `thalia-v11`.

### v13 (27/11/2026)
- Simulador "Quanto custa o meu horário?" na seção Valores: escolhe início e fim (ou atalho manhã/tarde/noite/diária/dia todo) e mostra o valor com a mesma regra das reservas (priceOf). Em período ou diária exatos, compara com o plano mensal. Some se o preço não estiver definido.
- Tour da sala em "O consultório": pontos que pulsam na foto panorâmica (cadeira, equipo, bancada, autoclave, ar-condicionado); ao tocar, mostra a foto de perto. Nomes dos equipamentos a confirmar com a Dra.
- Checklist de saída (área do dentista): barra de progresso, contagem de itens e item marcado riscado em verde.
- Nova reserva (área do dentista): faixa deslizante com os próximos 14 dias abertos e quantas horas livres cada um tem, acima do calendário.
- Cache `thalia-v10`. Testes e2e10, e2e11_seguranca e e2e10_visual: 0 falhas. Telas mudaram (página inicial, nova reserva e checklist).

### v12 (27/11/2026)
- Efeitos da página inicial, os mesmos 6 aprovados no site da Bruna, nas cores da Dra.: manchas suaves se movendo no fundo do topo; final do título trocando a cada 3,5 s ("do seu jeito." / "no seu horário." / "sem custo fixo." / "na palma da mão.", sempre na 2ª linha para a página não pular); linha que se desenha nos 4 passos de "Como funciona" (no celular os números se acendem ao aparecer); luz que segue o mouse nos cartões (passos, recursos e valores); brilho passando nos botões "Consultar horários"; ponto verde de "Agenda ao vivo" pulsando. Tudo parado com "reduzir movimento". Cache `thalia-v9`. Testes e2e10, e2e11_seguranca e e2e10_visual: 0 falhas. Tela inicial mudou (título em 3 linhas no computador).

### v10 (22/10/2026)
- Calculadora só para o administrador completo (sai da área do dentista e do administrador da agenda; o banco recusa; sem "liberar para os dentistas").
- Efeitos leves: botões com resposta ao toque, carregando e sem clique duplo; cartões e seções aparecendo; troca de abas e gavetas animadas; números do Resumo contando; topo com sombra; "voltar ao topo" no celular; login com entrada suave, erro em vermelho balançando, check de sucesso e foco destacado. Respeita "reduzir movimento".
- Espaçamento único (4/8/12/16/24/32 px) e cores de status iguais no site todo, conferidas no tema claro e escuro.
- Esqueleto de carregamento, avisos (toast), "Desfazer" por 5 s ao cancelar/excluir, puxar para atualizar no app, vibração ao reservar (Android), faixa de sem internet e último e-mail lembrado.
- Correção: tabela de Dentistas fazia a tela rolar para o lado no celular.

### v9 (21/10/2026)
- Login único ("Entrar"); admin vai para o painel, dentista para a área dele.
- Administradores em Ajustes → Administradores, com dois níveis (completo e agenda), histórico e trava no banco (RLS e funções). Atalho Painel ↔ Minha área de dentista. Nome do admin editável em Ajustes → Conta.
- Calculadora no painel e na área do dentista (doses por peso/idade, anestésico em tubetes, profilaxia AHA 2021, conversões), com fonte por item, liberação pela Dra. e histórico.

### v8
- Lembrete no WhatsApp nas listas de consultas; aniversariantes; receita e atestado em PDF; financeiro dos pacientes; backup .xlsx com lembrete; relatório de ocupação; seção "Estrutura e valores"; taxa por cancelamento fora do prazo e falta.

### v7
- Prazo de 4 horas; termos de uso com registro (`docs/termos-de-uso.md` = versão 1); logos novas; planos mensais (R$ 1.000 / R$ 600, crédito com 3 dias de aviso).

### v6
- Contato atualizado, "Lembrar de mim", editar/excluir dentista, preços por período, módulo de pacientes, manual e cartaz.

### v5
- Mobile mais limpo; ajustes pelo painel; Pix; lembrete de pagamento; recibo do mês; relatório mensal; Google Agenda; liberação de cadastros.

## Para depois
- Migrar a hospedagem para o Cloudflare Pages (uso comercial gratuito).
- Publicar o app na Play Store (taxa única de cerca de US$ 25).
- Domínio próprio (passo a passo no README).
