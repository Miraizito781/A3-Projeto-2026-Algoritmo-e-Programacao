# sprites

Os desenhos editáveis do jogo, no formato do Piskel (piskelapp.com, grátis e roda no navegador).

- `atletas/`: os 3 atletas da equipe, de costas (batalha) e de frente (escolha da posição).
- `rivais/`: os 9 rivais, com os mesmos nomes do `FFI.py`.
- `objetos/`: bola, estrela de impacto, taça e as copas da sala de troféus (bronze, prata, ouro e apagada).
- `icones/`: os ícones de 12x12 das telas de status, pontuação, troféus e créditos.

Cada personagem tem camadas separadas (corpo, rosto ou número, cabelo ou cabeça) e 3 quadros: parado, parado respirando (a parte de cima desce 1 pixel) e chutando (a perna levanta dobrando o joelho).

## Como mudar um desenho

1. Abra o piskelapp.com, clique em "Create Sprite" e importe o `.piskel` (menu "Import" no canto direito).
2. Edite e exporte como PNG em "Export" > "PNG", com os quadros lado a lado em uma linha só.
3. Salve por cima do PNG com o mesmo nome em `assets/sprites/` (mesma pasta: atletas, rivais, objetos ou icones) e salve o `.piskel` aqui também.

O jogo só lê os PNG de `assets/sprites/`, então não precisa mudar nada no código.
