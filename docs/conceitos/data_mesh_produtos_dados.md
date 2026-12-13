# Data Mesh e produtos de dados

**Data Mesh** organiza os dados por **domínios de negócio** com donos próprios, em vez de uma equipa central única.
Quatro princípios:

1. **Propriedade por domínio**: cada empresa/área é dona dos seus dados. Aqui: cada empresa tem os seus esquemas
   e o seu bundle.
2. **Dados como produto**: tabelas ouro com descrição, dono, SLA, qualidade e versão. Aqui: comentários nas tabelas,
   tags e expectativas.
3. **Plataforma self-service**: a equipa central dá as ferramentas. Aqui: `plataforma/`, `bibliotecas/`,
   `modelos/empresa` e `ferramentas/nova_empresa.ps1`.
4. **Governança federada**: regras comuns (Unity Catalog, convenções de nomes, tags) aplicadas por todos.

## Checklist de um produto de dados (ouro)

- [ ] Nome e descrição clara (`COMMENT`)
- [ ] Dono (tag `dono`) e consumidores conhecidos
- [ ] Grão e chaves documentados
- [ ] Expectativas de qualidade e frescura
- [ ] Permissões de leitura por grupo
- [ ] Linhagem visível no Unity Catalog
- [ ] Exemplos de consulta / espaço Genie

## Data Mesh vs. Data Fabric vs. Lakehouse

- **Lakehouse**: a arquitetura técnica (armazenamento + motor + governança).
- **Data Mesh**: a forma de organizar pessoas e responsabilidades sobre essa arquitetura.
- **Data Fabric**: ênfase em metadados ativos e integração automatizada entre fontes heterogéneas.
