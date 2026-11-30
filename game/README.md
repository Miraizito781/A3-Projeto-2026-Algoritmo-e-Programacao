# game

É a parte da janela (o "front"). As regras continuam todas no `FFI.py` do Marcelo; aqui a gente só mostra na tela.

- `jogo.py`: abre a janela, lê as teclas e chama a tela atual 30 vezes por segundo. Cada tela tem uma função para as teclas e outra para desenhar.
- `regras.py`: a ponte com o `FFI.py`. Guarda as mesmas variáveis do `main()` dele e joga um turno por vez usando o `executar_rodada()`, igual ao `jogar_desafio()`. Os textos da caixa de diálogo são os próprios `print` do `FFI.py`.
- `telas.py`: telas fora da batalha (início, nome, posição, menu e escolha da copa). O menu usa o `montar_opcoes()` do `FFI.py`.
- `fichas.py`: telas de consulta com ícones: status, pontuação, sala de troféus (copas e conquistas) e créditos. Os números vêm dos mesmos dicionários do `FFI.py`.
- `partida.py`: a batalha no estilo Pokémon. A animação é uma lista de passos e cada passo só troca uma imagem (quadro de chute, bola, barra, faixa de conquista), sem movimento suave.
- `visual.py`: coisas de desenho e som que todas as telas usam: letras, caixas, menus, barra de energia, música e efeitos.
