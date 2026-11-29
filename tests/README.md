# tests

Rode com `python -m pytest -q`. Os testes não abrem janela, então funcionam em qualquer PC.

- `test_regras.py`: o mais importante. Joga 60 partidas pelo `jogar_desafio()` original e as mesmas partidas pela janela, com o mesmo `random.seed`, e confere se o resultado é igual. Também testa copa, derrota, fuga e liberação das rotas.
- `test_telas.py`: aperta teclas nas telas de verdade, joga uma partida inteira pelo teclado, aperta teclas aleatórias pra ver se nada quebra e confere se todas as imagens, sons e letras existem.
- `conftest.py`: faz o pygame rodar sem janela e sem som durante os testes.
