# Auto Save Backup — Plugin para QGIS 3

Plugin para **QGIS 3.16+** que realiza backups automáticos e rotativos de projetos (`.qgz` / `.qgs`) e camadas vetoriais selecionadas (exportadas como Shapefile `.shp`), salvando cada versão com carimbo de data e hora (`AAAAMMDD_HHMMSS`).

---

## Funcionalidades

* **Seleção múltipla de camadas:** Escolha quais camadas vetoriais abertas no projeto devem entrar na rotina de backup.
* **Backup do arquivo de projeto:** Opção para incluir cópias do projeto `.qgz` ou `.qgs` sem interferir no arquivo ativo do QGIS.
* **Intervalo configurável:** Defina a frequência automática em minutos (de 1 min a 24h) ou dispare um backup manual a qualquer momento pelo botão **Executar Agora**.
* **Rotação automática (limite de cópias):** Define a quantidade máxima de backups mantidos por camada e por projeto, removendo automaticamente as versões mais antigas (incluindo todos os arquivos auxiliares do Shapefile: `.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`).
* **Diretório personalizável:** Por padrão, salva na pasta do projeto atual, mas permite escolher qualquer diretório de destino.
* **Salvamento seguro durante edição:** Caso uma camada selecionada esteja com o modo de edição aberto, o plugin salva as alterações pendentes antes de exportar o backup.

---

## Estrutura de Pastas Gerada

Dentro do diretório escolhido (ou na pasta do projeto), o plugin cria e organiza automaticamente a seguinte hierarquia:

```text
pasta_destino/
└── _backup/
    ├── projetos/
    │   └── meu_projeto_20261201_132500.qgz
    └── shapes/
        ├── limite_municipal/
        │   ├── limite_municipal_20261201_132500.shp
        │   ├── limite_municipal_20261201_132500.shx
        │   ├── limite_municipal_20261201_132500.dbf
        │   ├── limite_municipal_20261201_132500.prj
        │   └── limite_municipal_20261201_132500.cpg
        └── hidrografia/
            └── hidrografia_20261201_132500.shp