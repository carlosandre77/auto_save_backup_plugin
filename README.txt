Auto Save Backup - Plugin para QGIS 3
=====================================

Plugin para realização de backups automáticos e rotativos de arquivos de
projeto (.qgz/.qgs) e camadas vetoriais selecionadas (ESRI Shapefile).

Recursos principais:
- Seleção individual ou em lote das camadas vetoriais do projeto;
- Intervalo de execução configurável em minutos e opção de backup manual imediato;
- Controle de retenção (quantidade máxima de cópias mantidas por arquivo);
- Criação automática da estrutura _backup/projetos e _backup/shapes/<camada>;
- Escolha opcional de diretório raiz personalizado para os backups.

Instalação:
1. Copie a pasta 'auto_save_backup' para o diretório python/plugins do seu
   perfil ativo no QGIS (Configurações > Perfis de Usuário > Abrir Pasta do Perfil Ativo).
2. Reinicie o QGIS e ative 'Auto Save Backup' em Complementos > Gerenciar e Instalar Complementos.

Autor: Carlos André Carvalho da Silva
Repositório: https://github.com/carlosandre77/auto_save_backup