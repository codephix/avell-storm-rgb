# Diagnóstico

[Início](../README.md) · [Instalação](instalacao.md) · [Uso](uso.md)

## Verificação inicial

Com o pacote instalado, rode os comandos abaixo em um terminal da sessão gráfica.

```bash
avell-storm-rgb --verificar
uname -r
avell-storm-rgb --demo
```

Se você só tem o código-fonte, use `bash instalar.sh --verificar` e `bash instalar.sh --demo` na raiz do projeto. A demonstração permite separar problemas da interface de problemas do controlador.

## O controle físico está bloqueado

| Mensagem ou sintoma | Como proceder |
| --- | --- |
| Kernel esperado diferente do atual | Compare `uname -r` com a [tabela de compatibilidade](../README.md). Uma atualização pode exigir outra versão do módulo. Mantenha o sistema atualizado e use a demonstração enquanto faltar suporte. |
| Identificação incompatível | Compare fabricante, placa, SKU e BIOS. Outras revisões do mesmo modelo podem usar protocolos diferentes. Preserve as verificações do projeto. |
| Secure Boot ativo ou desconhecido | O módulo é experimental e sem assinatura. Mantenha as proteções do computador e use `--demo`. |
| Interface ACPI ausente ou já em uso | A ativação exige `INOU0000:00` disponível. Se outro driver controla o dispositivo, evite carregar dois controladores ao mesmo tempo. |
| Falha ao ativar com a verificação aprovada | Confirme se abriu o painel instalado em uma sessão gráfica com autenticação Polkit. A etapa de ativação ainda precisa validar o recurso RGB e as leituras do controlador. |
| Teclado não confirmou o valor | O efeito é interrompido. Feche o painel, salve o trabalho e reinicie antes de tentar novamente. Se persistir, suspenda o uso do controle físico. |

## Problemas na interface

- **Sensor da CPU indisponível**. O modo de temperatura precisa de `coretemp` com `temp1_input` legível. Use cor fixa ou ciclo se o sensor estiver ausente.
- **O efeito parou**. Deixe a janela minimizada. Se alterou o intervalo, o brilho ou a cor, clique em **Aplicar** novamente.
- **O menu abre uma versão antiga**. Um atalho criado manualmente na pasta pessoal pode ter prioridade. Feche o painel anterior e execute `/usr/bin/avell-storm-rgb`.
- **Faltam cabeçalhos para compilar**. Verifique se o pacote `linux-headers-7.0.0-48-generic` está disponível. O instalador `.deb` já contém o módulo compilado para esse kernel.

## Relatar um problema

Abra uma [issue](https://github.com/codephix/avell-storm-rgb/issues/new) com a versão do aplicativo, versão do Ubuntu, resultado de `uname -r`, mensagem da verificação, modo escolhido e passos para reproduzir. Informe se a demonstração funciona. Remova dados pessoais, números de série, UUIDs e nomes de usuário de textos e imagens antes de publicar.
