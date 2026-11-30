# Problemas encontrados na versão com janela

Continuação do `PROBLEMAS ENCONTRADOS.txt` e do relatório em PDF da equipe. Aqui só entram problemas que aconteceram de verdade.

## Problema #6: abrir a janela abria o menu do terminal

**Problema:** a janela precisa usar as funções do `FFI.py`. Mas, ao fazer `import FFI`, o menu do terminal aparecia e o programa ficava esperando uma opção (sem terminal, dava `EOFError`).

**Motivo:** o `FFI.py` terminava chamando `main()` direto, então o menu rodava assim que o arquivo era importado.

**Correção:** a chamada virou `if __name__ == "__main__": main()`. Com isso o menu só abre quando rodamos `python FFI.py`. Foi a única mudança no código do Marcelo (3 linhas).

**Teste:** `docs/evidencias/problema6_import_ffi.txt` tem a saída real do antes e do depois. O teste `tests/test_regras.py` também importa o `FFI.py` e passa.

## Problema #7: letras que não existiam na fonte da janela

**Problema:** alguns textos do `FFI.py` usam `|` ("Você jogou: Chutar | O rival jogou: ...") e `[x]` (lista de conquistas). A fonte em pixel da janela não tinha esses símbolos, então eles iam aparecer como `?`.

**Motivo:** a fonte foi desenhada só com letras, números e acentos.

**Correção:** desenhamos `|`, `[` e `]` na `assets/fonte/fonte.png`, no mesmo estilo do `(` e do `)`.

**Teste:** o script que compara os textos do jogo com a fonte mostrou `faltando: ['#', '[', '\\', ']', '|']` (o `#` e o `\` não aparecem na tela). Depois da correção, o teste `test_fonte_tem_todas_as_letras_dos_textos` passa.

## Prints da janela de verdade

Tirados do `executavel/FootballFrontier.exe` aberto de verdade, no dia 29/11/2026:

- `docs/evidencias/janela_inicio.png`: tela inicial, só com START.
- `docs/evidencias/janela_menu.png`: menu do `montar_opcoes()` depois de criar o personagem.
- `docs/evidencias/janela_batalha.png`: começo da batalha, com o texto do `mostrar_rival()`.
- `docs/evidencias/janela_resultado_do_turno.png`: resultado de um turno, com o texto do `executar_rodada()`.
