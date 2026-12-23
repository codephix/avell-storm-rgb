# Teclado RGB Avell STORM 350

Painel independente para Ubuntu. Escolha uma cor, altere o brilho ou use um ciclo de cores no teclado inteiro. O modo de temperatura acompanha o sensor da CPU Intel.

![Painel em modo de demonstração](painel.png)

## Instalação rápida

Abra o terminal na pasta que contém o arquivo `.deb` e execute

```bash
sudo apt install ./avell-storm-rgb_1.0.0_amd64.deb
avell-storm-rgb --verificar
```

Para experimentar a interface sem acessar o teclado, execute `avell-storm-rgb --demo`. Esse modo também serve em máquinas sem o hardware compatível. O modo de temperatura requer o sensor Intel `coretemp`.

## Compatibilidade da versão 1.0.0

| Item | Requisito para ativar o RGB |
| --- | --- |
| Ambiente testado | Ubuntu 26.04, amd64, GTK 3 |
| Fabricante e placa | Avell STORM 350 |
| SKU | `NB003810` |
| BIOS | `N.1.04Ave01` |
| Kernel | `7.0.0-48-generic` |
| Teclado | Uniwill de uma zona, ACPI `INOU0000:00` com recurso RGB |
| Módulo | Experimental, sem assinatura. Ativação bloqueada com Secure Boot ativo |

Uma atualização do kernel ou da BIOS pode impedir a ativação. Mantenha as proteções e as atualizações do sistema. Aguarde uma versão validada para o novo ambiente em caso de incompatibilidade. Outros modelos podem usar protocolos diferentes.

## Ativar e usar

1. Salve o trabalho antes do primeiro teste. Módulos de kernel experimentais podem causar travamentos. O carregamento de um módulo externo sem assinatura fica registrado pelo kernel.
2. Abra **Teclado RGB Avell** pelo menu ou execute `avell-storm-rgb` como usuário normal.
3. Clique em **Ativar controle** e confirme a autenticação do sistema. A instalação não ativa o módulo. A ativação manual dura até a reinicialização. O painel recusa drivers conflitantes e confere a resposta do controlador antes de liberar a escrita.
4. Escolha uma cor ou digite um código como `#FF405C`. Selecione o brilho de 1 a 4 e clique em **Aplicar**. O hardware oferece 51 níveis por canal. A tonalidade física pode diferir da prévia.
5. **Restaurar** recupera a cor e o brilho lidos ao abrir o painel, quando disponíveis. **Apagar** desliga a luz.

Os efeitos atualizam a cada 5, 15 ou 30 segundos. Minimize a janela para manter o efeito. Fechar o painel interrompe o ciclo e mantém a última cor aplicada. A escala térmica usa azul abaixo de 60 °C, verde de 60 a 74 °C, amarelo de 75 a 87 °C e vermelho a partir de 88 °C. As cores são indicadores visuais.

O aplicativo funciona localmente. O pacote mantém os arquivos em `/usr/lib/avell-storm-rgb` e instala um comando, um atalho, um ícone e documentação. A ativação usa Polkit para dar acesso ao atributo RGB somente ao usuário autenticado. Não instala serviços de inicialização nem altera o GRUB, o kernel em disco ou o initramfs.

## Remover

Feche o painel e execute

```bash
sudo apt remove avell-storm-rgb
```

A remoção tenta descarregar o módulo quando ele foi ativado pelo pacote. Instalações manuais anteriores são independentes. Se já houver um painel local com o mesmo nome, feche-o e execute `avell-storm-rgb` para abrir a versão empacotada. Um atalho antigo na sua pasta pessoal pode ter prioridade no menu.

## Instalar a partir do código-fonte

Extraia o ZIP. No terminal, entre na pasta que contém `instalar.sh`. Execute sem sudo

```bash
bash instalar.sh --verificar
bash instalar.sh
```

O script verifica a máquina, pede autorização para instalar as ferramentas de compilação e os cabeçalhos correspondentes via APT, gera os arquivos em `dist/` e oferece a instalação do pacote. Para compilar sem instalar o aplicativo, use `bash build.sh` com `build-essential`, `kmod`, `zip`, `python3` e `linux-headers-7.0.0-48-generic` disponíveis.

## Testar e compartilhar

```bash
/usr/bin/python3 -I tests/verificar.py
/usr/bin/python3 -I tests/painel.py
```

O segundo teste usa uma sessão gráfica com GTK 3, PyGObject e Cairo. Os testes usam dados simulados. Nenhum deles carrega módulos ou altera o teclado real.

O pacote inclui uma cópia dos fontes em `/usr/share/doc/avell-storm-rgb/source`. A distribuição também oferece o ZIP de fontes e `SHA256SUMS`. Com os dois arquivos na mesma pasta, use `sha256sum -c SHA256SUMS` para verificar a integridade. Confira a procedência antes de instalar.

Licença [GPL-2.0-only](LICENSE). Consulte [origem e créditos](NOTICE.md). Este projeto é independente da Avell.
