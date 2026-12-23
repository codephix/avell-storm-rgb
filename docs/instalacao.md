# Instalação e remoção

[Início](../README.md) · [Uso](uso.md) · [Diagnóstico](diagnostico.md) · [Desenvolvimento](desenvolvimento.md)

## Escolha o download

A [versão 1.0.0](https://github.com/codephix/avell-storm-rgb/releases/tag/v1.0.0) oferece quatro arquivos do projeto.

| Arquivo | Quando usar |
| --- | --- |
| `avell-storm-rgb_1.0.0_amd64.deb` | Instalar pelo APT no Ubuntu amd64. |
| `Avell-Storm-RGB-1.0.0-completo.zip` | Levar o instalador, os fontes, a licença e as instruções para outro computador. Extraia o conteúdo em uma pasta vazia. |
| `avell-storm-rgb-1.0.0-fonte.zip` | Estudar, testar ou compilar a versão publicada. |
| `SHA256SUMS` | Verificar o instalador e o ZIP de fontes. |

### Conferir o download

Coloque o `.deb` e o `SHA256SUMS` na mesma pasta. Abra um terminal nela. O comando abaixo verifica os arquivos presentes que constam na lista. Confira se a linha com o nome do instalador termina em `OK`.

```bash
sha256sum --check --ignore-missing SHA256SUMS
```

Se você baixou o ZIP completo, o arquivo de somas fica dentro dele. Após a extração, execute `sha256sum --check SHA256SUMS` para verificar os dois arquivos. O hash do ZIP completo consta nas notas da versão. Se algum valor divergir, interrompa a instalação e baixe novamente da página do projeto. As somas ajudam a identificar corrupção do download e dependem da confiança na origem.

## Instalar o pacote

```bash
sudo apt install ./avell-storm-rgb_1.0.0_amd64.deb
avell-storm-rgb --verificar
```

O APT instala as dependências. O painel usa Python 3, GTK 3, PyGObject e Cairo. O sistema pode precisar de acesso à internet para obter pacotes ausentes.

A verificação consulta a identificação do equipamento, o kernel, a interface ACPI, possíveis conflitos e o estado do Secure Boot em UEFI. Ela termina com código `0` quando as verificações preliminares passam e `1` quando há impedimentos. O recurso RGB só é confirmado durante a ativação.

Execute `avell-storm-rgb --demo` para testar a interface. Para controlar o hardware compatível, siga o [guia de uso](uso.md). Execute o painel como usuário normal.

## Testar ou instalar a partir dos fontes

Extraia o ZIP de fontes e entre na pasta que contém `instalar.sh`. Para experimentar sem instalar o pacote, prepare as [dependências gráficas](desenvolvimento.md) e execute os comandos abaixo, um por vez.

```bash
bash instalar.sh --verificar
bash instalar.sh --demo
```

Se a verificação passar e você preferir compilar e instalar, execute como usuário normal.

```bash
bash instalar.sh
```

O script verifica a compatibilidade e solicita autorização para o APT instalar as ferramentas de compilação e os cabeçalhos do kernel. Em seguida, gera o pacote em `dist/` e chama o APT para instalá-lo. A compilação depende da disponibilidade dos cabeçalhos exatos.

## Remover

Se desejar recuperar a cor inicial, clique em **Restaurar** antes de fechar o painel. Feche a janela e execute o comando abaixo.

```bash
sudo apt remove avell-storm-rgb
```

O pacote tenta descarregar o módulo que ele próprio ativou. A remoção preserva instalações manuais independentes. A instalação não configura serviços de inicialização nem altera o GRUB, o kernel em disco ou o initramfs.
