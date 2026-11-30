# sprites

Os desenhos do jogo, em PNG. O jogo lê direto daqui.

- `atletas/`: os 3 atletas da equipe, de costas (batalha) e de frente (escolha da posição).
- `rivais/`: os 9 rivais, com os mesmos nomes do `FFI.py`.
- `objetos/`: bola, estrela de impacto, taça, as copas da sala de troféus e o ícone da janela.
- `icones/`: os ícones de 12x12 das telas de status, pontuação, troféus e créditos.

Os personagens têm 3 quadros lado a lado no mesmo PNG: parado, respirando (a parte de cima desce 1 pixel) e chutando.

## Como mudar um desenho

1. Abra o piskelapp.com (grátis, roda no navegador) e clique em "Create Sprite".
2. Em "Import", escolha o PNG e marque "Import as spritesheet", com a largura de um quadro (a largura do PNG dividida por 3).
3. Edite e exporte em "Export" > "PNG", com os quadros numa linha só.
4. Salve por cima do PNG com o mesmo nome. Não precisa mudar nada no código.
