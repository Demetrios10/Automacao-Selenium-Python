# Guia de manutenção e qualidade

## Responsabilidades e arquitetura

`core/` concentra navegador e evidências, `pages/` concentra interações de interface, `scripts/` demonstra uso e `tests/` mantém as expectativas. Use a fixture HTML local para regressão e a demo externa somente para diagnóstico.

## Verificação antes de enviar alterações

Execute na raiz do projeto, em um ambiente isolado. Consulte o README para a instalação e a suíte completa.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

A execução rápida não substitui os testes de integração/E2E definidos nos workflows. Confira o resultado e os artefatos da revisão no GitHub Actions.

## Riscos específicos

Evite sleeps fixos e seletores frágeis. Uma falha de captura não deve encobrir a falha original. Nunca publique massa de dados real.

## Checklist de revisão

- [ ] Nomes claros e funções com uma responsabilidade; preservar contratos públicos e a arquitetura existente.
- [ ] Cobrir o comportamento alterado com testes determinísticos, incluindo caso negativo ou de fronteira quando aplicável.
- [ ] Evitar código duplicado, dependências desnecessárias e dados sensíveis em código, logs ou relatórios.
- [ ] Atualizar configuração/documentação quando a execução mudar; preservar evidências históricas.
- [ ] Revisar o diff e verificar todos os checks aplicáveis antes do merge. Não tratar validação parcial como aprovação da suíte completa.
