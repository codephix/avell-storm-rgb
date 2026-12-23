# Como usar o painel

[Início](../README.md) · [Instalação](instalacao.md) · [Diagnóstico](diagnostico.md)

## Experimentar antes de ativar

Execute `avell-storm-rgb --demo`. Escolha **Cor fixa**, digite `#38BDFF`, ajuste o brilho para 3 e clique em **Simular**. A prévia mostra a cor escolhida sem ler ou escrever no teclado. Mesmo na demonstração, o modo de temperatura precisa do sensor Intel `coretemp`.

## Ativar o controle físico

1. Salve seu trabalho. O módulo experimental pode causar instabilidade.
2. Execute `avell-storm-rgb --verificar`. Se aparecer um impedimento, consulte o [diagnóstico](diagnostico.md).
3. Feche a demonstração e abra **Teclado RGB Avell** ou execute `avell-storm-rgb` como usuário normal.
4. Se o painel exibir **Ativar controle…**, clique nele, leia o aviso e confirme a autenticação do sistema. O auxiliar verifica o controlador antes de liberar o acesso ao usuário que iniciou a ação.
5. Selecione um modo e clique em **Aplicar**. O painel lê de volta o ajuste para conferir se o teclado o aceitou.

O carregamento do módulo externo sem assinatura fica registrado pelo kernel. Após reiniciar, a ativação é manual novamente.

## Escolher uma cor

Use uma das dez amostras, o botão **Escolher outra cor…** ou um valor hexadecimal de seis dígitos. Por exemplo, `#FF405C` produz um tom de vermelho rosado. O controlador dispõe de 51 níveis por canal. Tons próximos podem ficar iguais no teclado.

- **Brilho** permite escolher entre 1 e 4.
- **Apagar** interrompe o efeito e desliga a luz. Use esse botão para desligar em vez de selecionar preto.
- **Restaurar** interrompe o efeito e recupera a cor e o brilho registrados quando o painel se conectou ao teclado.

## Usar efeitos dinâmicos

Em **Ciclo de cores**, escolha a tonalidade de partida. O ciclo percorre 12 passos. Com intervalos de 5 segundos, uma volta leva cerca de um minuto.

Em **Temperatura da CPU**, o painel consulta o sensor Intel `coretemp` no intervalo escolhido.

| Temperatura lida | Cor |
| --- | --- |
| Abaixo de 60 °C | Azul |
| De 60 °C até menos de 75 °C | Verde |
| De 75 °C até menos de 88 °C | Amarelo |
| A partir de 88 °C | Vermelho |

Essas faixas são referências visuais do aplicativo. O painel não controla a ventoinha nem altera os limites térmicos do computador.

Para ambos os efeitos, escolha **5, 15 ou 30 segundos** e clique em **Aplicar**. Mantenha o painel aberto ou minimizado. Ao fechar a janela, o efeito para e a última cor permanece. Para trocar de modo ou intervalo, confirme novamente em **Aplicar**.
