# Desenvolvimento

[Início](../README.md) · [Instalação](instalacao.md) · [Diagnóstico](diagnostico.md)

## Obter o código

```bash
git clone https://github.com/codephix/avell-storm-rgb.git
cd avell-storm-rgb
```

A branch `main` acompanha o desenvolvimento. Para reproduzir os arquivos da versão 1.1.0, use `git switch --detach v1.1.0` em uma cópia limpa antes de compilar. A documentação em `main` evolui separadamente.

## Componentes

| Caminho | Responsabilidade |
| --- | --- |
| `app/teclado.py` | Interface GTK 3, prévia em Cairo, temporizadores, leitura do sensor e confirmação dos ajustes. |
| `app/compat.py` | Verificações preliminares de arquitetura, DMI, kernel, ACPI, conflitos e Secure Boot. |
| `app/ativar` | Auxiliar privilegiado chamado via `pkexec`. Repete as verificações e valida três leituras antes de conceder acesso ao atributo RGB. |
| `driver/avell_storm_rgb.c` | Módulo de plataforma que confirma a capacidade RGB, valida faixas e serializa as operações ACPI. |
| `packaging/` | Metadados Debian, comando, atalho do menu e rotina de remoção. |
| `build.sh` e `instalar.sh` | Geração dos arquivos de distribuição e instalação assistida pelo APT. |
| `tests/` | Verificações com identificação, teclado e temperatura simulados. |

O painel roda como usuário normal. O auxiliar concede ao solicitante acesso ao atributo `/sys/devices/platform/INOU0000:00/avell_rgb`. Quando carrega o módulo, cria `/run/avell-storm-rgb.loaded` para que a remoção do pacote identifique essa ativação. O arquivo desaparece ao reiniciar o sistema.

## Rodar a interface e os testes

Prepare as dependências em uma sessão gráfica do Ubuntu.

```bash
sudo apt install python3 python3-gi python3-gi-cairo gir1.2-gtk-3.0 librsvg2-common
bash instalar.sh --demo
```

Feche a janela de demonstração e execute os testes a partir da raiz do repositório, sem `sudo`.

```bash
/usr/bin/python3 -I tests/verificar.py
/usr/bin/python3 -I tests/painel.py
```

O primeiro teste cobre uma configuração aceita e recusas por placa, kernel, Secure Boot e conflito de driver. O segundo usa GTK em uma sessão gráfica, um arquivo temporário e dados simulados para testar a prévia, os efeitos e a restauração. Também verifica o isolamento da demonstração. Os testes não carregam módulos nem validam a resposta do firmware físico.

## Compilar e conferir o pacote

A versão 1.1.0 requer um ambiente Ubuntu amd64 com os cabeçalhos exatos do kernel de destino.

```bash
sudo apt install build-essential kmod zip python3 dpkg-dev linux-headers-7.0.0-48-generic
bash build.sh
(cd dist && sha256sum --check SHA256SUMS)
dpkg-deb --info dist/avell-storm-rgb_1.1.0_amd64.deb
```

O script compila o módulo em uma pasta temporária, confere o nome e a versão de kernel do binário e gera o `.deb`, o ZIP de fontes e `SHA256SUMS` em `dist/`. Essa etapa não instala nem carrega o módulo. O pacote inclui os fontes correspondentes em `/usr/share/doc/avell-storm-rgb/source`.

## Contribuir

Crie uma branch, faça uma alteração por vez e rode os testes relevantes. No pull request, descreva o comportamento esperado, os resultados e o que foi simulado ou conferido no hardware. Para propor suporte a outro modelo, registre primeiro a configuração e as evidências de compatibilidade em uma [issue](https://github.com/codephix/avell-storm-rgb/issues/new). Preserve os limites de escrita e as verificações de compatibilidade.

Atualize a lista explícita de arquivos de `build.sh` ao incluir novos fontes ou guias. Mantenha a [licença](../LICENSE) e os [créditos](../NOTICE.md) na distribuição.
