# Teclado RGB · Avell STORM 350

Controle a cor e o brilho do teclado no Ubuntu. O painel GTK oferece uma paleta de dez cores, seletor livre, entrada hexadecimal e cinco efeitos dinâmicos. A iluminação cobre o teclado inteiro em **uma única zona**.

[Baixar o instalador .deb](https://github.com/codephix/avell-storm-rgb/releases/download/v1.1.0/avell-storm-rgb_1.1.0_amd64.deb) · [Pacote completo e fontes](https://github.com/codephix/avell-storm-rgb/releases/tag/v1.1.0) · [Guia de uso](docs/uso.md) · [Solução de problemas](docs/diagnostico.md)

> [!WARNING]
> O módulo de kernel é experimental, sem assinatura e pode causar travamentos. Salve seu trabalho antes de ativá-lo. A instalação deixa o módulo inativo. Você pode experimentar o painel com `--demo` sem acessar o teclado.

## Compatibilidade

O nome comercial do notebook por si só é insuficiente. A versão 1.1.0 verifica a configuração abaixo antes de liberar o controle físico.

| Componente | Configuração |
| --- | --- |
| Ambiente testado | Ubuntu 26.04, amd64, GTK 3 |
| Fabricante e placa | Avell · STORM 350 |
| SKU e BIOS | `NB003810` · `N.1.04Ave01` |
| Kernel exato | `7.0.0-48-generic` |
| Controlador | Uniwill com ACPI `INOU0000:00` e suporte RGB |
| Secure Boot em UEFI | A ativação é bloqueada quando está ativo ou seu estado é desconhecido |

Mantenha as proteções e as atualizações do sistema. Se o kernel ou a BIOS forem diferentes, use a demonstração até que haja suporte para a sua configuração.

## Primeiros passos

Baixe o [pacote para Ubuntu amd64](https://github.com/codephix/avell-storm-rgb/releases/download/v1.1.0/avell-storm-rgb_1.1.0_amd64.deb). Abra o terminal na pasta do arquivo e execute os comandos abaixo. Consulte o [guia de instalação](docs/instalacao.md) para conferir a integridade do download ou testar a partir dos fontes.

```bash
sudo apt install ./avell-storm-rgb_1.1.0_amd64.deb
avell-storm-rgb --verificar
avell-storm-rgb --demo
```

No modo de demonstração, escolha uma cor e clique em **Simular**. Se a verificação indicar compatibilidade, feche a demonstração e abra **Teclado RGB Avell** pelo menu ou execute `avell-storm-rgb`. Clique em **Ativar controle…**, confirme a autorização do sistema, escolha a cor e clique em **Aplicar**. A ativação vale até a próxima reinicialização.

![Painel em demonstração com degradê azul e rosa, ajuste de brilho e velocidade média](painel.png)

## Modos de iluminação

| Modo | Funcionamento |
| --- | --- |
| Cor fixa | Selecione uma cor ou digite um valor como `#FF405C` e ajuste o brilho de 1 a 4. |
| Degradê personalizado | Escolha duas cores. O teclado passa gradualmente da primeira à segunda e volta. |
| Arco-íris suave | Percorre o espectro em 120 passos por volta. |
| Respiração | A intensidade da cor diminui e aumenta aos poucos. |
| Ciclo de cores | A tonalidade muda a cada 5, 15 ou 30 segundos. |
| Temperatura da CPU | A cor acompanha a leitura do sensor Intel `coretemp` em quatro faixas. |

Para os três novos efeitos, escolha velocidade **Lenta**, **Média** ou **Rápida**. Minimize o painel para manter os efeitos dinâmicos. Ao fechar a janela, o teclado mantém a última cor aplicada.

## Documentação

- [Instalação e remoção](docs/instalacao.md) explica os arquivos disponíveis, a verificação SHA-256 e a instalação a partir do código.
- [Uso do painel](docs/uso.md) mostra como restaurar a iluminação e interpretar as cores da CPU.
- [Diagnóstico](docs/diagnostico.md) reúne as soluções para incompatibilidade, falhas de ativação e sensor ausente.
- [Desenvolvimento](docs/desenvolvimento.md) descreve a arquitetura, as dependências, os testes e a geração dos pacotes.

## Licença e créditos

Projeto independente, sem vínculo oficial com a Avell. Distribuído sob [GPL-2.0-only](LICENSE). Consulte as [referências e atribuições](NOTICE.md).
