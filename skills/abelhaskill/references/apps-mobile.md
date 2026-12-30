# Aplicativos Android e iOS

## Escolher

| Situação | Use |
|---|---|
| Sistema web pronto, uso interno, sem loja | PWA |
| Web pronta que precisa de loja, câmera e notificação | Capacitor, com funções nativas de verdade |
| Aplicativo novo nas duas lojas | React Native com Expo, ou Flutter se a equipe já usa |
| Recurso profundo do sistema, widget, relógio | Kotlin com Compose e Swift com SwiftUI |

Só embrulhar o site em uma janela costuma ser recusado pela Apple. Avise antes de seguir por aí.

Gerar versão de iPhone exige Mac com Xcode ou serviço de compilação na nuvem, mais conta paga da Apple. Diga no começo.

## Dificuldades conhecidas e a saída

| Problema | Saída |
|---|---|
| Funciona no simulador e cai no aparelho | Testar a versão **de produção** em aparelho real antes de entregar |
| Pacotes incompatíveis | Usar o instalador da plataforma (`npx expo install`), conferir com `npx expo-doctor`, travar versões |
| Teclado cobre o campo | Tratar área segura e teclado em toda tela com formulário |
| Perde dados sem internet | Fila local com identificador único, envio repetível e aviso de pendente |
| Notificação não chega | Pedir permissão no momento certo, testar aberto, em segundo plano e fechado |
| Localização ou tarefa em segundo plano para | O sistema mata; use o serviço próprio, justifique a permissão e tenha plano B |
| Lista engasga | Lista virtualizada, imagem no tamanho exibido |
| Voltar do Android fecha tudo | Testar botão e gesto em cada tela |
| Chave vazou | Nada secreto dentro do aplicativo; chamada sensível passa pelo servidor |
| Atualização quebra quem não atualizou | API compatível com a versão anterior e aviso de versão mínima |
| Perdeu a chave de assinatura | Cópia segura e assinatura gerenciada pela loja |

Parecer nativo: navegação, gestos, letras do sistema aumentadas, modo escuro e textos de permissão que explicam o motivo.

## Regras das lojas

Conferidas em **30/12/2026**. Mudam todo ano: confirme na página oficial antes de publicar.

**Google Play**
- Aplicativo novo e atualização: alvo Android 16 (API 36) ou maior desde 31/08/2026.
- Pacote AAB e bibliotecas nativas compatíveis com páginas de 16 KB.
- Conta pessoal criada depois de 13/11/2023: teste fechado com 12 pessoas por 14 dias seguidos antes de publicar. Avise no início.
- No Brasil, desde 30/09/2026, aplicativos precisam estar registrados por desenvolvedor verificado.
- Formulário de segurança de dados igual ao que o aplicativo faz.

**App Store**
- Compilar com Xcode 26 e SDK do iOS 26 ou maior. A partir de abril de 2027, SDK do iOS 27 e alvo mínimo iOS 15.
- Manifesto de privacidade, inclusive das bibliotecas, e ficha de privacidade coerente.
- Nenhuma função escondida ou inacabada; descreva todas nas notas para o revisor.

**Nas duas**
- Exclusão de conta dentro do aplicativo, quando ele cria conta. O Google também pede um link na web.
- Política de privacidade publicada e verdadeira.
- Conta de demonstração funcionando, com o servidor no ar.
- Conteúdo digital normalmente usa o pagamento da loja; comida, produto e serviço físico não. Há exceções por país.
- Conteúdo de usuários: filtro, denúncia e bloqueio.
- Pedir só permissão usada. Nenhum botão morto nem texto provisório.

## Testar

Telas em web: `testar.py`. Nativo: Maestro ou o teste da plataforma, com print por passo. Android pela linha de comando:

```
adb logcat -c
adb logcat -d "*:E"
adb exec-out screencap -p > tela.png
```

Confira: instalação limpa, atualização por cima da anterior, sem internet, permissão negada, ligação no meio, letra grande, aparelho barato, volta do segundo plano após horas.

Não envie para a loja, não crie conta e não aceite contrato pelo usuário. Entregue o pacote, os textos e a lista do que ele precisa fazer.
