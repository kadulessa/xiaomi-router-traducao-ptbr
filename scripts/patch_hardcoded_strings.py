# -*- coding: utf-8 -*-
"""
Corrige textos chineses escritos diretamente (hardcoded) nos templates
HTML/JS da interface web do MiWiFi, fora do mecanismo de catalogo .po/.lmo
que apply_pt_br_translation.py cuida de instalar.

Uso (com o Python embarcado que vem dentro do proprio xmir-patcher, copiando
antes este arquivo e gateway.py para a mesma pasta, ou para dentro de
xmir-patcher-main/python/, por causa da restricao de import desse Python):

    xmir-patcher-main\\python\\python.exe patch_hardcoded_strings.py 192.168.4.3 192.168.4.2

Para cada arquivo listado em FILES, baixa-o do roteador via SSH/SCP, aplica
as substituicoes literais de REPLACEMENTS e, se algo mudou, faz upload de
volta. Antes de qualquer alteracao, salva uma copia do arquivo original como
<arquivo>.orig-ptbr no proprio roteador (se ainda nao existir), para poder
reverter manualmente a qualquer momento. Rodar o script varias vezes e
seguro (idempotente): nada e alterado se as strings em chines ja nao
estiverem mais presentes.

IMPORTANTE: uma atualizacao de firmware restaura esses arquivos originais;
depois de atualizar o firmware, basta rodar este script de novo.

Um arquivo listado em FILES que nao existe em um roteador especifico
(por exemplo, telas de WAN dupla ou Docker, presentes apenas em alguns
modelos) e simplesmente ignorado com a mensagem "cannot download".

Limitacoes conhecidas (deixadas de fora de proposito):
  - Os documentos legais (inc/agreement*.htm, inc/privacy*.htm) nao sao
    tocados: sao dezenas de paragrafos de texto juridico denso, e o risco
    de uma traducao imprecisa supera o beneficio.
  - A logica do agendador de reinicializacao (inc/sysinfo.js.htm) usa os
    nomes dos dias da semana em chines tanto para exibir quanto para
    comparar valores internamente. Traduzir so a exibicao quebraria essa
    logica, e nao ha como testar isso com seguranca; foi deixado em chines
    de proposito.
"""
import sys
from gateway import Gateway

REPLACEMENTS = [
    ('<span>频段</span>', '<span>Faixa</span>'),
    ('Wi-Fi密码：', 'Senha do Wi-Fi: '),
    ('连接设备数量：', 'Dispositivos conectados: '),
    ('连接设备数量', 'Dispositivos conectados'),
    ('Wi-Fi名称：', 'Nome do Wi-Fi: '),
    ('>设置<', '>Configurar<'),
    ('当前系统时间：', 'Hora atual do sistema: '),
    ('>Wi-Fi名称<', '>Nome do Wi-Fi<'),
    ('Mesh组网设备', 'Dispositivos da rede Mesh'),
    ('Wi-Fi密码: 未设置', 'Senha do Wi-Fi: Não definida'),
    ("msg = '拨号成功'", "msg = 'Discagem bem-sucedida'"),
    ('>断开</a>', '>Desconectar</a>'),
    ('当前系统时区：', 'Fuso horário atual do sistema: '),
    ('*如需修改时区，请切换到主Mesh路由进行修改，会自动同步到子Mesh路由', '*Para alterar o fuso horário, mude para o roteador Mesh principal; a alteração será sincronizada automaticamente para os roteadores Mesh secundários'),
    ('Mesh 组网设备', 'Dispositivos da rede Mesh'),
    ('<span>已纳入家人上网保护</span>', '<span>Incluído na proteção parental</span>'),
    ('当前Wi-Fi的加密方式为超强加密（WPA3），在该模式下部分型号手机可能存在兼容性问题', 'A criptografia atual do Wi-Fi é WPA3 (criptografia máxima); alguns modelos de celular podem ter problemas de compatibilidade nesse modo'),
    ('<p>1. NFC功能开启</p>', '<p>1. Função NFC ativada</p>'),
    ('<p>2. 屏幕处于亮屏解锁的状态</p>', '<p>2. Tela acesa e desbloqueada</p>'),
    ('<h3>漫游</h3>', '<h3>Roaming</h3>'),
    ('*拒绝阈值：路由器检测到移动设备信号强度小于此值时，拒绝设备接入路由器;', '*Limite de rejeição: quando o roteador detecta que o sinal do dispositivo móvel está abaixo deste valor, recusa a conexão do dispositivo;'),
    ('踢除阈值：路由器检测到移动设备信号强度小于此值时，将强制已上线的设备下线;', 'Limite de desconexão: quando o roteador detecta que o sinal do dispositivo móvel está abaixo deste valor, força a desconexão do dispositivo já conectado;'),
    ('设置”拒绝阈值”和”踢除阈值”，可引导弱信号设备漫游，”拒绝阈值”通常比”踢除阈值”高3-5dBm，适用于以下三种场景：', 'Configurar o "limite de rejeição" e o "limite de desconexão" ajuda a direcionar dispositivos com sinal fraco para o roaming; o "limite de rejeição" costuma ser 3-5dBm maior que o "limite de desconexão". Útil nos três cenários a seguir:'),
    ('1.家中有多台路由器时，将弱信号接入设备引导到信号较好的路由器，达到良好上线体验;', '1. Quando há vários roteadores em casa, direciona dispositivos com sinal fraco para o roteador com melhor sinal, garantindo uma boa experiência de conexão;'),
    (' 2.家中有单台路由器时，接入设备在某些位置因为Wi-Fi信号太弱而上网体验差，引导设备切换到3G/4G以保证上网体验;', ' 2. Quando há apenas um roteador em casa, dispositivos em locais com sinal Wi-Fi muito fraco podem ter má experiência; o recurso direciona o dispositivo a mudar para 3G/4G para manter a conexão;'),
    ('3.路由器上接入用户较多时，踢除弱信号接入设备，减轻路由器压力，让信号好的设备有更好上网体验;', '3. Quando há muitos usuários conectados ao roteador, desconecta dispositivos com sinal fraco para reduzir a carga do roteador, melhorando a experiência dos dispositivos com bom sinal;'),
    ('警告：开启此功能后，可能会导致某些设备无法接入路由器，影响用户的正常上网体验，建议非专业人士请勿开启。', 'Aviso: ativar este recurso pode impedir que alguns dispositivos se conectem ao roteador, afetando a experiência normal de uso. Não recomendado para usuários não especializados.'),
    ('dBm(取值范围-95~-65)', 'dBm (intervalo: -95 a -65)'),
    ('dBm(取值范围-100~-70)', 'dBm (intervalo: -100 a -70)'),
    ('dBm(取值范围-85~-55)', 'dBm (intervalo: -85 a -55)'),
    ('dBm(取值范围-90~-60)', 'dBm (intervalo: -90 a -60)'),
    ('<span class="wifi5gTit">5GHz</span> 选项', '<span class="wifi5gTit">5GHz</span> Opções'),
    ("option:contains('自动')", "option:contains('Automático')"),
    ('Mesh模式下不支持DFS信道选择（52-64）和149-165信道选择', 'No modo Mesh não é possível selecionar canais DFS (52-64) e 149-165'),
    ('该信道属于DFS信道，当与不支持DFS信道的设备组网时，可能导致组网失败，是否继续？', 'Este canal é um canal DFS; se houver dispositivos sem suporte a DFS na rede Mesh, a configuração pode falhar. Deseja continuar?'),
    ('id="meshDialogCancel">取消<', 'id="meshDialogCancel">Cancelar<'),
    ('id="meshDialogOpen">继续<', 'id="meshDialogOpen">Continuar<'),
    ('title: "提示",', 'title: "Aviso",'),
    ('1.该操作将重启Wi-Fi并导致Wi-Fi下的所有设备失去连接；<br/>2.关闭5GHz Wi-Fi，将无法添加子Mesh节点；是否确认修改？', '1. Esta ação reiniciará o Wi-Fi e todos os dispositivos conectados perderão a conexão;<br/>2. Desativar o Wi-Fi 5GHz impedirá adicionar nós Mesh secundários; confirma a alteração?'),
    ('此路由器支持安装Docker到直连的存储设备中，请插入EXT4格式的USB存储设备，之后点击安装Docker按钮下载Docker文件到此存储设备中。', 'Este roteador permite instalar o Docker em um dispositivo de armazenamento conectado diretamente. Conecte um dispositivo USB em formato EXT4 e clique em Instalar Docker para baixar os arquivos do Docker para esse dispositivo.'),
    ('注意：<p>', 'Atenção:<p>'),
    ('1.建议先开启虚拟内存扩展空间，再安装Docker<p>', '1. Recomendamos ativar a extensão de memória virtual antes de instalar o Docker<p>'),
    ('2.Docker运行前如果开启了虚拟内存，使用过程中不建议关闭虚拟内存或者更换USB存储设备<p>', '2. Se a memória virtual estiver ativa antes de executar o Docker, não desative a memória virtual nem troque o dispositivo USB durante o uso<p>'),
    ('<span>安装Docker</span>', '<span>Instalar Docker</span>'),
    ('<span class="info">如何使用Docker</span>', '<span class="info">Como usar o Docker</span>'),
    ('（默认用户名：admin   密码：admin）', '(usuário padrão: admin, senha: admin)'),
    ('Docker文件安装中，请勿拔出与路由器相连的存储器', 'Instalando arquivos do Docker, não remova o armazenamento conectado ao roteador'),
    ('第三方管理安装中，请勿拔出与路由器相连的存储器', 'Instalando a ferramenta de terceiros, não remova o armazenamento conectado ao roteador'),
    ('执行此操作将会安装docker文件到EXT4格式与此路由器直连的存储器中，', 'Esta ação instalará os arquivos do Docker no armazenamento em formato EXT4 conectado diretamente a este roteador,'),
    ('请确认是否继续进行？(推荐创建在已扩展虚拟内存的存储位置上)', 'Confirma continuar? (recomendamos criar em um local de armazenamento com memória virtual já expandida)'),
    ('<div class="hd-tips-desc">双WAN功能介绍</div>', '<div class="hd-tips-desc">Sobre o WAN duplo</div>'),
    ('双WAN功能介绍', 'Sobre o WAN duplo'),
    ('什么是双WAN？', 'O que é WAN duplo?'),
    ('双WAN功能是指支持两条外网宽带线路同时工作以带来更佳的网络体验，其主要的功能如下：', 'O WAN duplo permite que duas conexões de banda larga funcionem ao mesmo tempo para uma melhor experiência de rede. Principais recursos:'),
    ('1.开启双WAN功能后会与部分功能冲突，若仍想使用冲突功能，请先尝试关闭双WAN后再试', '1. Ativar o WAN duplo entra em conflito com alguns recursos; para usá-los, desative o WAN duplo primeiro'),
    ('4.双WAN功能仅支持IPv4，IPV6及IPTV功能仅支持在WAN1上部署', '4. O WAN duplo suporta apenas IPv4; IPv6 e IPTV só funcionam na porta WAN1'),
    ('中进行WAN口配置', ' para configurar a porta WAN'),
    ('<div class="help-content-header">什么是双 WAN？</div>', '<div class="help-content-header">O que é WAN duplo?</div>'),
    ('<div class="help-content-title">双 WAN功能是指支持两条外网宽带线路同时工作以带来更佳的网络体验，其主要的功能如下：</div>', '<div class="help-content-title">O WAN duplo permite que duas conexões de banda larga funcionem ao mesmo tempo para uma melhor experiência de rede. Principais recursos:</div>'),
    ('（1）增加带宽（带宽聚合模式）：可同时使用两条外网宽带线路以增加外网总带宽，实现更大的下载速率', '(1) Aumento de banda (modo de agregação): usa as duas linhas simultaneamente para aumentar a banda total e a velocidade de download'),
    ('（2）冗余备份（WAN1优先，WAN2备份/WAN2优先，WAN1备份）：如果其中一条外网宽带出现故障，可以数据分流到另一条宽带上，以保障与外部网络连通', '(2) Backup redundante (WAN1 prioridade/WAN2 backup ou WAN2 prioridade/WAN1 backup): se uma linha falhar, o tráfego é desviado para a outra, mantendo a conexão externa'),
    ('（3）外网路径选择（带宽聚合模式）：可选择部分设备的数据优先通过固定的WAN口宽带，比如部分数据走移动网络，部分数据走电信网络', '(3) Escolha de caminho externo (modo de agregação): escolha que o tráfego de certos dispositivos use preferencialmente uma porta WAN fixa, por exemplo, parte pela rede móvel e parte pela operadora fixa'),
    ('<p class="help-content-tips">注意：</p>', '<p class="help-content-tips">Atenção:</p>'),
    ('1.开启双 WAN功能后会与部分功能冲突，若仍想使用冲突功能，请先尝试关闭双 WAN后再试', '1. Ativar o WAN duplo entra em conflito com alguns recursos; para usá-los, desative o WAN duplo primeiro'),
    ('2.若某些终端设备出现金融类app无法正常使用的情况，可尝试在“WAN口策略”功能中将该设备设置为“WAN1优先”或“WAN2优先”后再试', '2. Se algum dispositivo tiver problemas com apps financeiros, tente defini-lo como "WAN1 prioridade" ou "WAN2 prioridade" em "Política de porta WAN"'),
    ('3.请勿将WAN1或WAN2口与其他Mesh组网设备相连', '3. Não conecte as portas WAN1 ou WAN2 a outros dispositivos da rede Mesh'),
    ('4.双 WAN功能仅支持IPv4，IPV6及IPTV功能仅支持在WAN1上部署', '4. O WAN duplo suporta apenas IPv4; IPv6 e IPTV só funcionam na porta WAN1'),
    ('<span class="selectWanLink">“-”</span>中进行WAN口配置', '<span class="selectWanLink">"-"</span> para configurar a porta WAN'),
    ('<span class="speed-name">WAN1口</span>', '<span class="speed-name">Porta WAN1</span>'),
    ('<span class="speed-name">WAN2口</span>', '<span class="speed-name">Porta WAN2</span>'),
    ('content : "确认是否关闭双 WAN功能",', 'content : "Confirma desativar o WAN duplo?",'),
    ('content : "确认是否关闭双WAN功能",', 'content : "Confirma desativar o WAN duplo?",'),
    ("title : opts.title || '设置中',", "title : opts.title || 'Configurando',"),
    ("content : opts.content || '设置中，请稍等...',", "content : opts.content || 'Configurando, aguarde...',"),
    ('网口自定义新增的', 'Adicionado manualmente'),
    ('<p>配置生效过程中连接在路由器上的有线设备会短暂断开网络，且以下功能会无法使用：</p>\\', '<p>Durante a aplicação da configuração, os dispositivos cabeados conectados ao roteador perderão a conexão brevemente, e os recursos abaixo ficarão indisponíveis:</p>\\'),
    ('<p>1. 此路已生效的VPN服务</p>\\', '<p>1. Serviços de VPN já ativos neste roteador</p>\\'),
    ('<p>2. QoS智能限速服务</p>\\', '<p>2. Serviço de limite de velocidade inteligente do QoS</p>\\'),
    ('<p>3. 智能选择WAN口功能</p>\\', '<p>3. Função de seleção inteligente de porta WAN</p>\\'),
    ('<p>确认保存吗？</p>\\', '<p>Confirma salvar?</p>\\'),
    ('<p>设置成功</p>', '<p>Configuração salva</p>'),
    ('document.title = "Redmi路由器";', 'document.title = "Roteador Redmi";'),
    ('document.title = "小米路由器";', 'document.title = "Roteador Xiaomi";'),
    ("$.alert('请选择要添加的设备');", "$.alert('Selecione o dispositivo a adicionar');"),
    ("$('#mesh-add-loading').find('p').html('正在扩展Mesh节点(1-2分钟)...')", "$('#mesh-add-loading').find('p').html('Expandindo nó Mesh (1-2 minutos)...')"),
    ("$('#mesh-add-loading').find('p').html('正在同步Mesh节点配置...')", "$('#mesh-add-loading').find('p').html('Sincronizando configuração do nó Mesh...')"),
    ("$('.d-hd').html('搜索并添加Mesh节点');", "$('.d-hd').html('Buscar e adicionar nó Mesh');"),
    ("$('.d-hd').html('没有搜索到可用的mesh节点');", "$('.d-hd').html('Nenhum nó Mesh disponível encontrado');"),
    ('var content = \'<p>检测到Mesh网络均为有线组网，<a href="<%=luci.dispatcher.build_url("web","setting","wifi")%>">您可以开放专有回程频段以获得更好的Wi-Fi体验</a></p>\'', 'var content = \'<p>Detectamos que a rede Mesh é toda cabeada. <a href="<%=luci.dispatcher.build_url("web","setting","wifi")%>">Você pode liberar a faixa dedicada de backhaul para uma melhor experiência de Wi-Fi</a></p>\''),
    ('<button class="mesh_buttons" id="mesh_search">开始搜索</button>', '<button class="mesh_buttons" id="mesh_search">Iniciar busca</button>'),
    ('为保证Mesh网络良好的使用体验，当前至多可支持10台Mesh路由器组网，更多Mesh路由器建议组成新的Mesh网络。', 'Para garantir uma boa experiência na rede Mesh, no máximo 10 roteadores Mesh são suportados atualmente; para mais roteadores, recomendamos formar uma nova rede Mesh.'),
    ('<button class="mesh_buttons" id="mesh-close-button">知道了</button>', '<button class="mesh_buttons" id="mesh-close-button">Entendi</button>'),
    ('搜索并添加Mesh节点时，请先到Wi-Fi设置页面，开启5G Wi-Fi。', 'Para buscar e adicionar nós Mesh, ative primeiro o Wi-Fi 5G na página de configurações de Wi-Fi.'),
    ('<button class="mesh_buttons" id="setting-5G-button">去开启</button>', '<button class="mesh_buttons" id="setting-5G-button">Ativar agora</button>'),
    ('<div class="mesh_content" style="text-align:center">搜索Mesh子路由...</div>', '<div class="mesh_content" style="text-align:center">Buscando roteador Mesh secundário...</div>'),
    ('<button class="mesh_buttons" id="mesh_search_cancle">取消</button>', '<button class="mesh_buttons" id="mesh_search_cancle">Cancelar</button>'),
    ('<button class="mesh_Dbuttons mesh_add_Dbuttons " id="show_locate_select">添加</button>', '<button class="mesh_Dbuttons mesh_add_Dbuttons " id="show_locate_select">Adicionar</button>'),
    ('<button class="mesh_Dbuttons mesh_research_Dbuttons" id="mesh-research-btn">重试</button>', '<button class="mesh_Dbuttons mesh_research_Dbuttons" id="mesh-research-btn">Tentar novamente</button>'),
    ('<p>可以尝试以下方法：</p>', '<p>Você pode tentar os seguintes métodos:</p>'),
    ('<p>1、确认主路由与待添加的子路由均支持小米Mesh组网功能：<a href="http://www1.miwifi.com/mesh_device/index.html" target="_blank">支持小米Mesh组网的路由产品</a></p>', '<p>1. Confirme que o roteador principal e o secundário a adicionar suportam a rede Mesh Xiaomi: <a href="http://www1.miwifi.com/mesh_device/index.html" target="_blank">Produtos compatíveis com Mesh Xiaomi</a></p>'),
    ('<p>2、确保待添加的子路由处于未配置状态（长按Reset按钮5秒后即可恢复成未配置状态）;', '2. Certifique-se de que o roteador secundário esteja não configurado (segure o botão Reset por 5 segundos para restaurar);'),
    ('<p>3、将待添加的子路由靠近主路由并重试（注意保持1米以外的距离以免干扰）；', '3. Aproxime o roteador secundário do principal e tente novamente (mantenha pelo menos 1 metro de distância para evitar interferência);'),
    ('<p>4、将待添加的子路由升至最新固件，并重置后重试</p>', '<p>4. Atualize o roteador secundário para o firmware mais recente e tente novamente após resetar</p>'),
    ('<button class="mesh_buttons" id="mesh_re_search">重新搜索</button>', '<button class="mesh_buttons" id="mesh_re_search">Buscar novamente</button>'),
    ('<p>1、将待添加的子路由靠近主路由并重试（注意保持1米以外的距离以免干扰）；', '1. Aproxime o roteador secundário do principal e tente novamente (mantenha pelo menos 1 metro de distância para evitar interferência);'),
    ('<p>2、将主路由升至最新固件版本；', '2. Atualize o roteador principal para a versão de firmware mais recente;'),
    ('<p>3、将待添加的子路由升至最新固件，并重置后重试（长按Reset按钮5秒后即可重置）</p>', '3. Atualize o roteador secundário para o firmware mais recente e tente novamente após resetar (segure o botão Reset por 5 segundos)'),
    ('<button class="mesh_buttons" id="mesh_re_try">重试</button>', '<button class="mesh_buttons" id="mesh_re_try">Tentar novamente</button>'),
    ('<option selected value="客厅">客厅</option>', '<option selected value="Sala">Sala</option>'),
    ('<option value="主卧">主卧</option>', '<option value="Quarto principal">Quarto principal</option>'),
    ('<option value="次卧">次卧</option>', '<option value="Quarto secundário">Quarto secundário</option>'),
    ('<option value="书房">书房</option>', '<option value="Escritório">Escritório</option>'),
    ('<option value="厨房">厨房</option>', '<option value="Cozinha">Cozinha</option>'),
    ('<option value="办公室">办公室</option>', '<option value="Sala de trabalho">Sala de trabalho</option>'),
    ('<option value="地下室">地下室</option>', '<option value="Porão">Porão</option>'),
    ('<option value="卫生间">卫生间</option>', '<option value="Banheiro">Banheiro</option>'),
    ('<option value="阁楼">阁楼</option>', '<option value="Sótão">Sótão</option>'),
    ('<option value="阳台">阳台</option>', '<option value="Varanda">Varanda</option>'),
    ('<option value="餐厅">餐厅</option>', '<option value="Sala de jantar">Sala de jantar</option>'),
    ('<button class="mesh_buttons" id="mesh_search_add">确认</button>', '<button class="mesh_buttons" id="mesh_search_add">Confirmar</button>'),
    ('content : "确认是否关闭LAN口聚合功能",', 'content : "Confirma desativar a agregação de portas LAN?",'),
    ('$(this).find(".service").text("聚合口")', '$(this).find(".service").text("Porta agregada")'),
    ('<p>不同形态的网口不能聚合，比如1G网口不能和2.5G网口聚合</p>', '<p>Portas de velocidades diferentes não podem ser agregadas, por exemplo uma porta 1G não pode ser agregada com uma porta 2.5G</p>'),
    ('<div class="lagItemMsg">请选择需要聚合的两个LAN口</div>', '<div class="lagItemMsg">Selecione as duas portas LAN a serem agregadas</div>'),
    ('<p>无线中继模式下，暂不支持Mesh组网。</p>', '<p>No modo repetidor sem fio, a rede Mesh ainda não é suportada.</p>'),
    ('<p style="margin-bottom:20px">若当前已完成Mesh组网，将自动断开。</p>', '<p style="margin-bottom:20px">Se a rede Mesh já estiver configurada, ela será desconectada automaticamente.</p>'),
    ('title: "温馨提示",', 'title: "Aviso",'),
    ('<p>虚拟内存创建中...</p>', '<p>Criando memória virtual...</p>'),
    ('<p>虚拟内存删除中...</p>', '<p>Excluindo memória virtual...</p>'),
    ('$( \'#flashstatus\' ).html( \'正在安装固件， <span style="color:red">请不要切断路由器电源</span>\' );', '$( \'#flashstatus\' ).html( \'Instalando firmware, <span style="color:red">não desligue o roteador</span>\' );'),
    ("7: '没有磁盘空间',", "7: 'Sem espaço em disco',"),
    ("8: '下载失败',", "8: 'Falha no download',"),
    ("9: '升级包校验失败',", "9: 'Falha na verificação do pacote de atualização',"),
    ("10: '刷写失败'", "10: 'Falha na gravação'"),
    ("$( '#flashstatus' ).html( msg[status] + ',固件安装失败,请刷新重试' );", "$( '#flashstatus' ).html( msg[status] + ', falha ao instalar o firmware, atualize a página e tente novamente' );"),
    ("alert( '升级失败，请重试' );", "alert( 'Falha na atualização, tente novamente' );"),
    ("action : '升级路由器固件',", "action : 'Atualizar firmware do roteador',"),
    ("var dlgFlashStart = $.dialog({width: 400,title:'升级固件',content:'路由器固件升级中，请耐心等待...'}).lock();", "var dlgFlashStart = $.dialog({width: 400,title:'Atualizando firmware',content:'Atualizando o firmware do roteador, aguarde...'}).lock();"),
    ("$('#uploadFormBtn').prop('disabled', true).find('span').html('文件上传中...');", "$('#uploadFormBtn').prop('disabled', true).find('span').html('Enviando arquivo...');"),
    ("$('#uploadFormBtn').prop('disabled', false).find('span').html('上传并安装固件');", "$('#uploadFormBtn').prop('disabled', false).find('span').html('Enviar e instalar firmware');"),
    ("err.html('你未选择文件，请重新选择').show();", "err.html('Nenhum arquivo selecionado. Selecione novamente').show();"),
    ("err.html('文件格式错误，请重新选择').show();", "err.html('Formato de arquivo inválido. Selecione novamente').show();"),
    ("alert('系统错误，请重试。');", "alert('Erro do sistema. Tente novamente.');"),
    ('WAN口&nbsp;IP:&nbsp;&nbsp;{$wanip}', 'IP da porta WAN:&nbsp;&nbsp;{$wanip}'),
    ('{if($arr[i].proto == 3)}TCP和UDP{/if}', '{if($arr[i].proto == 3)}TCP e UDP{/if}'),
    ("$('#guest-limit li:first .num').text('无限制').addClass('txt');", "$('#guest-limit li:first .num').text('Sem limite').addClass('txt');"),
    ("$('#guest-limit li:last .num').text('无限制').addClass('txt');", "$('#guest-limit li:last .num').text('Sem limite').addClass('txt');"),
    ("$('#local-limit li:first .num').text('无限制').addClass('txt');", "$('#local-limit li:first .num').text('Sem limite').addClass('txt');"),
    ("$('#local-limit li:last .num').text('无限制').addClass('txt');", "$('#local-limit li:last .num').text('Sem limite').addClass('txt');"),
    ('$.alert( "添加失败，Mesh路由不能添加到黑名单" );', '$.alert( "Falha ao adicionar: roteadores Mesh não podem ser adicionados à lista negra" );'),
    ('<em class="t">WAN IPv6地址前缀长度默认为128位</em>', '<em class="t">O tamanho padrão do prefixo do endereço IPv6 da WAN é 128 bits</em>'),
    ('<em class="t">LAN IPv6前缀需要以::结尾</em>', '<em class="t">O prefixo IPv6 da LAN precisa terminar com "::"</em>'),
    ('<em class="t">选填</em>', '<em class="t">Opcional</em>'),
    ('<p style="margin-bottom:20px;">适用于没有给路由分配 IPv6前缀的上网环境，例如：上级光猫拨号</p>', '<p style="margin-bottom:20px;">Indicado para conexões onde o roteador não recebe um prefixo IPv6, por exemplo: discagem via modem óptico superior</p>'),
    ('<span class="k"></span><span class="v"></span>静态IPv6', '<span class="k"></span><span class="v"></span>IPv6 estático'),
    ("$('#ipv6Set .dummy').html('静态IPv6');", "$('#ipv6Set .dummy').html('IPv6 estático');"),
    ('<div>易用</div>', '<div>Fácil de usar</div>'),
    ('<div class="des">全新小米WiFi APP 极简操作，享受生活</div>', '<div class="des">O novo app Xiaomi Wi-Fi, simples de usar, para aproveitar a vida</div>'),
    ('<div>安全</div>', '<div>Seguro</div>'),
    ('<div class="des">7x24小时安全防护 一键拉黑蹭网老王</div>', '<div class="des">Proteção de segurança 24/7, bloqueie quem usa sua rede sem permissão com um clique</div>'),
    ('<div>加速</div>', '<div>Velocidade</div>'),
    ('<div class="des">提高带宽，游戏加速 团战胜人一筹</div>', '<div class="des">Aumenta a banda e acelera jogos, leve vantagem nas partidas</div>'),
    ('<div>赚钱</div>', '<div>Ganhe dinheiro</div>'),
    ('<div class="des">分享WiFi赚点钱 欢迎老王来蹭网</div>', '<div class="des">Compartilhe seu Wi-Fi e ganhe um dinheiro extra</div>'),
    ('<li><div class="ico wifi"></div><div class="des">全新小米WiFi APP 极简操作，享受生活</div></li>', '<li><div class="ico wifi"></div><div class="des">O novo app Xiaomi Wi-Fi, simples de usar, para aproveitar a vida</div></li>'),
    ('<li><div class="ico safe"></div><div class="des">7*24小时安全防护 一键拉黑蹭网老王</div></li>', '<li><div class="ico safe"></div><div class="des">Proteção de segurança 24/7, bloqueie quem usa sua rede sem permissão com um clique</div></li>'),
    ('<li id="gamespeedup"><div class="ico gamespeedup"></div><div class="des">提高带宽，游戏加速 团战胜人一筹</div></li>', '<li id="gamespeedup"><div class="ico gamespeedup"></div><div class="des">Aumenta a banda e acelera jogos, leve vantagem nas partidas</div></li>'),
    ('<li id="money"><div class="ico money"></div><div class="des">分享WiFi赚点钱 欢迎老王来蹭网</div></li>', '<li id="money"><div class="ico money"></div><div class="des">Compartilhe seu Wi-Fi e ganhe um dinheiro extra</div></li>'),
    ('">暂不需要</a>', '">Agora não</a>'),
    ('欢迎使用小米路由器', 'Bem-vindo ao roteador Xiaomi'),
    ('欢迎使用小米路由器Mesh', 'Bem-vindo ao roteador Xiaomi Mesh'),
    ('下载小米WiFi APP管理路由器', 'Baixe o app Xiaomi Wi-Fi para gerenciar o roteador'),
    ('您需要使用小米WiFi APP对路由器进行初始化设置', 'Você precisa usar o app Xiaomi Wi-Fi para fazer a configuração inicial do roteador'),
    ('请扫描上方二维码，下载安装小米WiFi APP', 'Escaneie o QR code acima para baixar e instalar o app Xiaomi Wi-Fi'),
    ('"100":"黑色",', '"100":"Preto",'),
    ('"101":"白色",', '"101":"Branco",'),
    ('"102":"橘色",', '"102":"Laranja",'),
    ('"103":"绿色",', '"103":"Verde",'),
    ('"104":"蓝色",', '"104":"Azul",'),
    ('"105":"粉色"', '"105":"Rosa"'),
    ("$('.info em').html('网关')", "$('.info em').html('Gateway')"),
    ('此路由已生效的VPN服务', 'Serviço de VPN já ativo neste roteador'),
    ('.text("自动");', '.text("Automático");'),
    ('静态IPv6</li>', 'IPv6 estático</li>'),
    ('适用于没有给路由分配IPv6前缀的上网环境，例如：上级光猫拨号', 'Aplicável a ambientes onde o roteador não recebeu um prefixo IPv6, por exemplo: discagem feita pela ONT'),
    ('搜索Mesh节点路由...', 'Procurando roteadores de nó Mesh...'),
    ('1、确认主路由与待添加的子路由均支持小米Mesh组网功能：<a href="http://www1.miwifi.com/wap.html" target="_blank">支持小米Mesh组网的路由产品</a>', '1. Confirme que o roteador principal e o roteador secundário a ser adicionado suportam a função de rede Mesh da Xiaomi: <a href="http://www1.miwifi.com/wap.html" target="_blank">Produtos de roteador compatíveis com Mesh Xiaomi</a>'),
    ("$('#blue').html('当前路由器_'+rsp.graph.locale+'(网关)');", "$('#blue').html('Roteador atual_'+rsp.graph.locale+'(Gateway)');"),
    ("$('#blue').html('当前路由器_'+rsp.graph.locale);", "$('#blue').html('Roteador atual_'+rsp.graph.locale);"),
    ('{if($arr[i].proto == 3)}TCP和UDP{/if}', '{if($arr[i].proto == 3)}TCP e UDP{/if}'),
    ('<h3>漫游</h3>', '<h3>Roaming</h3>'),
    ('*拒绝阈值：路由器检测到移动设备信号强度小于此值时，拒绝设备接入路由器;', '*Limite de rejeição: quando o roteador detecta que a força do sinal do dispositivo móvel é menor que este valor, ele rejeita a conexão do dispositivo;'),
    ('踢除阈值：路由器检测到移动设备信号强度小于此值时，将强制已上线的设备下线;', 'Limite de desconexão: quando o roteador detecta que a força do sinal de um dispositivo já conectado é menor que este valor, ele força a desconexão do dispositivo;'),
    ('设置”拒绝阈值”和”踢除阈值”，可引导弱信号设备漫游，”拒绝阈值”通常比”踢除阈值”高3-5dBm，适用于以下三种场景：', 'Configurar o "limite de rejeição" e o "limite de desconexão" pode direcionar dispositivos com sinal fraco a fazer roaming; o "limite de rejeição" costuma ser 3-5dBm maior que o "limite de desconexão", aplicável aos três cenários a seguir:'),
    ('1.家中有多台路由器时，将弱信号接入设备引导到信号较好的路由器，达到良好上线体验;', '1. Quando há vários roteadores em casa, direciona dispositivos com sinal fraco para o roteador com melhor sinal, proporcionando uma boa experiência de conexão;'),
    (' 2.家中有单台路由器时，接入设备在某些位置因为Wi-Fi信号太弱而上网体验差，引导设备切换到3G/4G以保证上网体验;', ' 2. Quando há apenas um roteador em casa, em locais onde o sinal Wi-Fi é fraco e a experiência de navegação é ruim, direciona o dispositivo a alternar para 3G/4G para garantir a experiência de navegação;'),
    ('3.路由器上接入用户较多时，踢除弱信号接入设备，减轻路由器压力，让信号好的设备有更好上网体验;', '3. Quando há muitos usuários conectados ao roteador, desconecta dispositivos com sinal fraco para aliviar a carga do roteador, proporcionando melhor experiência aos dispositivos com bom sinal;'),
    ('警告：开启此功能后，可能会导致某些设备无法接入路由器，影响用户的正常上网体验，建议非专业人士请勿开启。', 'Aviso: ao ativar esta função, alguns dispositivos podem não conseguir se conectar ao roteador, afetando a experiência normal de navegação. Recomenda-se que usuários não especializados não a ativem.'),
    ('dBm(取值范围-95~-65)', 'dBm (intervalo -95~-65)'),
    ('dBm(取值范围-100~-70)', 'dBm (intervalo -100~-70)'),
    ('dBm(取值范围-85~-55)', 'dBm (intervalo -85~-55)'),
    ('dBm(取值范围-90~-60)', 'dBm (intervalo -90~-60)'),
    ('Mesh模式下不支持DFS信道选择（52-64）</em>', 'No modo Mesh não é possível selecionar canais DFS (52-64)</em>'),
    ("content : '<p>1.开启此功能，可能会影响Mesh路由器之间回程链路的稳定性，建议在子Mesh路由指示灯为蓝色时开启；</p><p>2.开启此功能，可能会造成接入终端短暂断开连接，一般可自动重连，或重启终端设备。</p> ',", "content : '<p>1. Ativar esta função pode afetar a estabilidade do link de backhaul entre os roteadores Mesh; recomenda-se ativá-la quando a luz indicadora do roteador Mesh secundário estiver azul;</p><p>2. Ativar esta função pode causar desconexões breves dos terminais conectados, que geralmente se reconectam automaticamente, ou pode ser necessário reiniciar o dispositivo.</p> ',"),
    ("$.alert( '成功开启多终端接入优先' ).lock();", "$.alert( 'Prioridade de acesso multiterminal ativada com sucesso' ).lock();"),
    ("$.alert( '开启多终端接入优先失败' ).lock();", "$.alert( 'Falha ao ativar a prioridade de acesso multiterminal' ).lock();"),
    ("$.alert( '成功关闭多终端接入优先' ).lock();", "$.alert( 'Prioridade de acesso multiterminal desativada com sucesso' ).lock();"),
    ("$.alert( '关闭多终端接入优先失败' ).lock();", "$.alert( 'Falha ao desativar a prioridade de acesso multiterminal' ).lock();"),
    ('content = \'<div style="text-align: left">1.该操作将重启Wi-Fi并导致Wi-Fi下的所有设备失去连接；<br/>2.关闭5GHz Wi-Fi，将无法添加子Mesh节点；<br/>是否确认修改？</div>\';', 'content = \'<div style="text-align: left">1. Esta operação reiniciará o Wi-Fi e fará com que todos os dispositivos conectados percam a conexão;<br/>2. Ao desativar o Wi-Fi de 5GHz, não será possível adicionar nós Mesh secundários;<br/>Confirma a alteração?</div>\';'),
    ('请靠近主路由', 'Aproxime-se do roteador principal'),
]

FILES = [
    '/usr/lib/lua/luci/view/web/apindex.htm',
    '/usr/lib/lua/luci/view/web/index.htm',
    '/usr/lib/lua/luci/view/web/inc/sysinfo.htm',
    '/usr/lib/lua/luci/view/web/inc/sysinfo_ap.htm',
    '/usr/lib/lua/luci/view/web/apsetting/roam.htm',
    '/usr/lib/lua/luci/view/web/apsetting/wifi.htm',
    '/usr/lib/lua/luci/view/web/inc/accesscontrol.js.htm',
    '/usr/lib/lua/luci/view/web/inc/docker.htm',
    '/usr/lib/lua/luci/view/web/inc/dual-wan.htm',
    '/usr/lib/lua/luci/view/web/inc/dual-wan.js.htm',
    '/usr/lib/lua/luci/view/web/inc/g.js.htm',
    '/usr/lib/lua/luci/view/web/inc/header.htm',
    '/usr/lib/lua/luci/view/web/inc/lan_lag.htm',
    '/usr/lib/lua/luci/view/web/inc/netmod.htm',
    '/usr/lib/lua/luci/view/web/inc/netmod.js.htm',
    '/usr/lib/lua/luci/view/web/inc/store.js.htm',
    '/usr/lib/lua/luci/view/web/inc/upgrade.js.htm',
    '/usr/lib/lua/luci/view/web/inc/wanCheck.htm',
    '/usr/lib/lua/luci/view/web/inc/wanCheck.js.htm',
    '/usr/lib/lua/luci/view/web/setting/ddns.htm',
    '/usr/lib/lua/luci/view/web/setting/nat.htm',
    '/usr/lib/lua/luci/view/web/setting/qos.htm',
    '/usr/lib/lua/luci/view/web/setting/safe.htm',
    '/usr/lib/lua/luci/view/web/setting/upgrade_manual.htm',
    '/usr/lib/lua/luci/view/web/setting/wan.htm',
    '/usr/lib/lua/luci/view/web/setting/wifi.htm',
    '/usr/lib/lua/luci/view/web/topograph.htm',
    '/usr/lib/lua/luci/view/web/sysauth.htm',
    '/usr/lib/lua/luci/view/web/init/bind.htm',
    '/usr/lib/lua/luci/view/web/init/guide.htm',
    '/usr/lib/lua/luci/view/web/init/guidetoapp.htm',
    '/usr/lib/lua/luci/view/web/init/guidetoapp_uninit.htm',
    '/usr/lib/lua/luci/view/web/inc/wifi.html',
    '/usr/lib/lua/luci/view/web/inc/sysinfo.js.htm',
    '/usr/lib/lua/luci/view/web/setting/nat_dmz.htm',
    '/usr/lib/lua/luci/view/web/setting/upnp.htm',
]

def patch_router(ip):
    print(f"=== {ip} ===")
    gw = Gateway(detect_device=False, detect_ssh=False)
    gw.ip_addr = ip
    gw.detect_ssh(verbose=1, interactive=False)
    for remote_path in FILES:
        local_tmp = "tmp_patch_hardcoded.htm"
        bak_remote = remote_path + ".orig-ptbr"
        check = gw.run_cmd(f"test -f \'{bak_remote}\' && echo EXISTS || echo MISSING")
        try:
            gw.download(remote_path, local_tmp, verbose=0)
        except Exception as e:
            print(f"  skip {remote_path}: cannot download ({e})")
            continue
        with open(local_tmp, encoding="utf-8", newline="") as f:
            content = f.read()
        orig_content = content
        for zh, pt in REPLACEMENTS:
            content = content.replace(zh, pt)
        if content == orig_content:
            print(f"  {remote_path}: nothing to patch")
            continue
        if "EXISTS" not in check:
            gw.run_cmd(f"cp \'{remote_path}\' \'{bak_remote}\'")
            print(f"  backed up {remote_path} -> {bak_remote}")
        # newline="" avoids Python's universal-newline translation, which on
        # Windows would turn \n into \r\n and corrupt the LuCI Lua template
        # parser on upload (this broke the login page once already).
        with open(local_tmp, "w", encoding="utf-8", newline="") as f:
            f.write(content)
        gw.upload(local_tmp, remote_path, verbose=0)
        print(f"  patched {remote_path}")
    gw.run_cmd("rm -f /tmp/luci-indexcache")
    print(f"  cache cleared for {ip}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python patch_hardcoded_strings.py <ip1> [ip2] ...")
        sys.exit(1)
    for ip in sys.argv[1:]:
        patch_router(ip)

