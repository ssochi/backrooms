// All player-facing text, English + Simplified Chinese.
export const STRINGS = {
  en: {
    title: 'BACKROOMS',
    subtitle: 'LOST TAPE',
    play: 'PLAY TAPE',
    cont: 'CONTINUE',
    zoneLoading: 'LOADING',
    levels: 'SELECT A PLACE (TESTING)',
    levelsBack: 'BACK',
    places: { store: 'THE STORE', lobby: 'THE LOBBY', a2: 'THE STAIRWELL', gallery: 'THE GALLERY', house: 'THE HOUSE', pits: 'THE PITS', copy: 'THE COPY' },
    resume: 'RESUME',
    restart: 'REWIND TO LAST MARK',
    quit: 'EJECT',
    settings: 'SETTINGS',
    credits: 'CREDITS',
    language: 'LANGUAGE',
    langName: 'ENGLISH',
    sensitivity: 'MOUSE SENSITIVITY',
    invert: 'INVERT MOUSE Y',
    volume: 'VOLUME',
    brightness: 'BRIGHTNESS',
    on: 'ON',
    off: 'OFF',
    back: 'BACK',
    loading: 'LOADING TAPE',
    clickToStart: 'CLICK TO CONTINUE',
    headphones: 'Headphones recommended. Contains flashing lights and loud noises.',
    controls:
      'MOUSE look · W A S D move · SHIFT run · C crouch · F camera light · E interact · RIGHT MOUSE zoom · ESC pause',
    hintMove: 'W A S D  move      MOUSE  look',
    hintMoveDrag: 'W A S D  move      HOLD LEFT MOUSE + DRAG  look',
    hintRun: 'SHIFT  run      C  crouch',
    hintLight: 'F  camera light',
    hintListen: 'Stand still. Listen.',
    hintZoom: 'RIGHT MOUSE  zoom',
    wallMap: { line: 'LINE', tv: 'TV?', dark: 'DARK', door: 'DOOR?', here: 'camp' },
    galleryMap: { yard: 'YARD', noway: 'no way in', cellar: 'cellar', hole: 'hole', me: 'me', exit: 'FIRE EXIT', dont: "don't", up: 'goes UP' },
    boardMap: { hall: 'PILLARS (dark)', sticks: 'my sticks', pits: 'PITS', door: 'green door?', chute: 'chute', offices: 'OFFICES',
      you: 'you are here', street: 'street', house: 'NOT THEM', rope: 'rope = mine', rope2: "can't climb it" },
    missing: ['MISSING', 'THEO LINDQVIST', "24 · 6'1\" · brown hair · glasses", 'Last seen at work on the night shift,', 'Halvorsen Home Furnishings,', 'Tuesday March 8, 1994', 'If you know ANYTHING please call', '555-0143'],
    hintFrame: 'RIGHT MOUSE  zoom  (frame your shot)',
    // the writing room (A2): one person, a long time, a marker and a key
    wallWriting: {
      big: ["DON'T ANSWER IT", 'COUNT THE LIGHTS'],
      red: ['IT LEARNS\nYOUR VOICE'],
      scratch: ['I WAS HERE FIRST'],
      words: ['no', 'not again', '48', 'why', "DON'T", 'hum', 'still here', 'day 9', 'day 30?', 'listen',
        'quiet', "I'm sorry", 'the door was HERE', 'it watches the lights', 'not real', 'count', '||||  ||',
        'SLEEP', "don't run", 'W', 'it was nice once', 'they moved it', 'home', 'NO'],
      scrawl: [
        ['even if it sounds like', 'someone you know', 'ESPECIALLY then'],
        ['the hum is good', 'when the hum stops, hide', '~~run~~ hide'],
        ['47', '~~48~~ 47', '46??', 'they move them'],
        ['stay where it hums', 'it hates the hum'],
      ],
      floor: ['IF IT COMES', 'GO DOWN'],
    },
    hintCrack: 'C  crouch  ·  squeeze through',
    hintChase: 'SHIFT  RUN.  FOLLOW THE BLUE TAPE TO THE CRACK',
    read: 'READ',
    open: 'OPEN',
    locked: 'LOCKED',
    take: 'TAKE',
    flip: 'SWITCH',
    pull: 'PULL',
    play: 'PLAY',
    stop: 'STOP',
    switchOff: 'SWITCH OFF',
    watch: 'WATCH',
    look: 'LOOK',
    search: 'SEARCH',
    grab: 'GRAB',
    crawl: 'CRAWL IN',
    unlatch: 'OPEN',
    study: 'LOOK',
    push: 'PUSH',
    listen: 'LISTEN',
    answer: 'ANSWER',
    close: 'E / ESC  close',
    readHint: 'E  put it down      MOUSE  move it      RIGHT MOUSE  closer      Q  text',
    transcriptClose: 'Q  hide text',
    pauseOsd: 'PAUSE',
    playOsd: 'PLAY',
    rewOsd: 'REW',
    noSignal: 'NO SIGNAL',
    batteryLow: 'BATTERY',
    lockLost: 'CLICK TO RESUME',
    scrollCue: 'W / S · WHEEL  scroll',
    noWebGL: 'This tape needs WebGL 2. Turn on hardware acceleration in your browser settings, or try another browser.',
    creditsText: `<b>BACKROOMS — LOST TAPE</b><br>A fan-made game inspired by Kane Pixels' <i>The Backrooms</i> (found-footage series).
      Original story, characters and code; not affiliated with Kane Parsons or A24.<br><br>
      Rendering: three.js · Lighting baked with Blender Cycles · Textures: ambientCG (CC0) ·
      Fonts: VT323, Reenie Beanie, Caveat, Long Cang (SIL OFL)<br>All sounds are real recordings from Freesound.org, used under CC0 or CC BY 4.0
      (excerpted, trimmed, level-matched and looped; no other changes unless noted in AUDIO_CREDITS.md).`,
    soundsHead: 'SOUNDS',
    notes: {
      camp_note: {
        head: 'notebook page, torn out, folded in four',
        hand: `Tues? Wed? my watch quit on day 2

if you're reading this you fell in the same way we did. sorry. don't bother looking for where you came in, it's gone

we tied the red line off here and walked it out till the spool ran out. there's a DOOR at the end. real fire door, EXIT sign lit up. Dan found it. it won't open

- the humming is the lights. if it goes quiet don't stop
- if somebody calls you it's ~~not~~ **NOT** one of us. it copies voices. don't go to it
- it's tall. it can't fit through the cracks in the walls so if you see one __GET IN IT__
- don't run down a long straight hall with it behind you. turn corners
- camera light off unless you need it. pretty sure it sees it

Dan took the 2nd spool to mark the rest. that was 6 hrs ago. going after him
>>M.`,
        body: `Tues? Wed? my watch quit on day 2

if you're reading this you fell in the same way we did. sorry. don't bother looking for where you came in, it's gone

we tied the red line off here and walked it out till the spool ran out. there's a DOOR at the end. real fire door, EXIT sign lit up. Dan found it. it won't open

- the humming is the lights. if it goes quiet don't stop
- if somebody calls you it's not NOT one of us. it copies voices. don't go to it
- it's tall. it can't fit through the cracks in the walls so if you see one GET IN IT
- don't run down a long straight hall with it behind you. turn corners
- camera light off unless you need it. pretty sure it sees it

Dan took the 2nd spool to mark the rest. that was 6 hrs ago. going after him
— M.`,
      },
      cut_note: {
        head: 'index card, taped to the carpet',
        hand: `**LINE'S CUT HERE**
not us. the end looks chewed

Dan taped arrows on the floor the rest of the way. they stop before the door, after that look for the red EXIT light

door's locked. magnet lock, you can hear it hum. same power as the lights??

crack in a wall near the end. it can't get in there`,
        body: `LINE'S CUT HERE
not us. the end looks chewed

Dan taped arrows on the floor the rest of the way. they stop before the door, after that look for the red EXIT light

door's locked. magnet lock, you can hear it hum. same power as the lights??

crack in a wall near the end. it can't get in there`,
      },
      lobby_camp: {
        head: 'notebook page, torn out, folded in four',
        hand: `day 3? my watch stopped

if you found this you fell in like we did. sorry. we looked for the way back up, there isn't one

the red line is ours, follow it. Dan went ahead to see where it ends. that was this morning I think. I'm going to look for him

if somebody calls your name ~~don't~~ **DON'T** answer

>>Marta`,
        body: `day 3? my watch stopped

if you found this you fell in like we did. sorry. we looked for the way back up, there isn't one

the red line is ours, follow it. Dan went ahead to see where it ends. that was this morning I think. I'm going to look for him

if somebody calls your name DON'T answer

— Marta`,
      },
      lobby_cut: {
        head: 'index card, taped to the carpet',
        hand: `**LINE'S CUT HERE**
not by us. the end's all chewed up

Dan's orange cord starts at this outlet. he ran it somewhere. I can hear a TV

>>M.`,
        body: `LINE'S CUT HERE
not by us. the end's all chewed up

Dan's orange cord starts at this outlet. he ran it somewhere. I can hear a TV

— M.`,
      },
      fridge_note: {
        head: 'index card under a fridge magnet',
        hand: `Dan's tape is in the VCR. watch it

the door's past the dark rooms. look for a red light low in a wall, you have to squeeze through

don't wait for me
>>M.`,
        body: `Dan's tape is in the VCR. watch it

the door's past the dark rooms. look for a red light low in a wall, you have to squeeze through

don't wait for me
— M.`,
      },
      store_note: {
        head: 'notepad page, on the office desk',
        hand: `For the film kid -

back door's on the latch. shoot whatever you like, just don't pull the covers off, the auction people are funny about it

basement light's been going all week. there's a flashlight in the desk somewhere

your mom's mug is still on the shelf down there if you want it

>>Gerry

p.s. lock up after. and stay away from the far wall down there, it's ~~damp~~ soft, nobody's looked at it`,
        body: `For the film kid -

back door's on the latch. shoot whatever you like, just don't pull the covers off, the auction people are funny about it

basement light's been going all week. there's a flashlight in the desk somewhere

your mom's mug is still on the shelf down there if you want it

— Gerry

p.s. lock up after. and stay away from the far wall down there, it's soft, nobody's looked at it`,
      },
      cache_note: {
        head: 'notebook page, left on a battery pack',
        hand: `M -
left you a battery. the camera light eats them

I'm going on past the end of the line. I'll tape arrows down so you can find me

>>D`,
        body: `M -
left you a battery. the camera light eats them

I'm going on past the end of the line. I'll tape arrows down so you can find me

— D`,
      },
      marta_log: {
        head: 'her notebook, left open by her sleeping bag',
        hand: `day 4?? watch is stuck at 2:10

- fell through the floor in the writing room. 3m? landed on a mattress. somebody dragged it under the hole. the stains on it are old
- cellar. like a house. furnace is running. switch at the bottom of the stairs works
- up here it's all white. lights on. a yard in the middle with daylight. no way in, tried every window
- out of line. the red's gone

fire exit at the end of the south hall. it goes **UP**, not out. it's yellow again up there, ~~older~~ different paper

no other door. Dan must have gone through. so I'm going

D - 1 battery on the case. it's yours`,
        body: `day 4?? watch is stuck at 2:10

- fell through the floor in the writing room. 3m? landed on a mattress. somebody dragged it under the hole. the stains on it are old
- cellar. like a house. furnace is running. switch at the bottom of the stairs works
- up here it's all white. lights on. a yard in the middle with daylight. no way in, tried every window
- out of line. the red's gone

fire exit at the end of the south hall. it goes UP, not out. it's yellow again up there, different paper

no other door. Dan must have gone through. so I'm going

D - 1 battery on the case. it's yours`,
      },
      marta_house: {
        head: 'a page torn out of a book, folded small, in the top of her pack',
        hand: `D

out of paper, this is out of one of their books. none of the books have anything written in them. I checked like 20

the big clock in the living room is the only one here that goes. I think it's even right

there's a keyhole in the brown door. a hall and little stairs behind it. somebody went up the stairs while I was looking. **not you**, you don't walk like that

it sleeps in the ~~back~~ room at the end. I got about 3m from it. it didn't move

the pack's too loud so I'm leaving it. going down the hole by the brown door, there's water down there I can hear it

__don't wake it up__
>>M.`,
        body: `D

out of paper, this is out of one of their books. none of the books have anything written in them. I checked like 20

the big clock in the living room is the only one here that goes. I think it's even right

there's a keyhole in the brown door. a hall and little stairs behind it. somebody went up the stairs while I was looking. not you, you don't walk like that

it sleeps in the room at the end. I got about 3m from it. it didn't move

the pack's too loud so I'm leaving it. going down the hole by the brown door, there's water down there I can hear it

don't wake it up
— M.`,
      },
      marta_t4: {
        head: 'a sheet of copier paper from the offices, folded in four, on top of a camcorder tape in the suitcase',
        hand: `D

pit 9's plank cracked under me on the way back across. if you're reading this down here, that's why. sorry

the rope's mine. it's tied round a cabinet on the far side, I came down it to look around. I can't get back up it, I tried till my hands gave out. ~~once~~ something pulled me up it halfway once and let go. I didn't see what

the window isn't a window. there's a street out there and nobody on it. somebody calls from the house in the middle. it does voices. **don't go over there**

the phones ring for you. let them

my last tape's in here. it's for you. I'm going to try the rope again
>>M.`,
        body: `D

pit 9's plank cracked under me on the way back across. if you're reading this down here, that's why. sorry

the rope's mine. it's tied round a cabinet on the far side, I came down it to look around. I can't get back up it, I tried till my hands gave out. something pulled me up it halfway once and let go. I didn't see what

the window isn't a window. there's a street out there and nobody on it. somebody calls from the house in the middle. it does voices. don't go over there

the phones ring for you. let them

my last tape's in here. it's for you. I'm going to try the rope again
— M.`,
      },
      marta_last: {
        head: 'a page torn out of a spiral notebook, under the radio on the sheeted table, ballpoint',
        hand: `D

this is the store. it isn't. it doesn't know what the store looked like with the lights on. look at the sofas

the radio picks me up sometimes. if you hear me on it, that's me. if you hear me anywhere else **it isn't**

it comes when the TV goes off. ~~the~~ there's a crack in the back wall next to the staff door. the door doesn't open, don't waste time on it. a phone rings back there. go to the phone

there's a fire door. I opened it once and went down and came back up. I don't know why I came back up
>>M.`,
        body: `D

this is the store. it isn't. it doesn't know what the store looked like with the lights on. look at the sofas

the radio picks me up sometimes. if you hear me on it, that's me. if you hear me anywhere else it isn't

it comes when the TV goes off. there's a crack in the back wall next to the staff door. the door doesn't open, don't waste time on it. a phone rings back there. go to the phone

there's a fire door. I opened it once and went down and came back up. I don't know why I came back up
— M.`,
      },
    },
    endCard: `This tape was recovered in March 1997 from the sub-basement stairwell of a vacant office building, 40 km from where its owner was last seen.

The stairwell door had been bricked over from the inside since 1981.

The owner of the camera has not been found.`,
    endChapter: 'END OF TAPE 1',
    thanks: 'Thank you for playing.',
  },
  zh: {
    title: '后室',
    subtitle: '遗失的录像带',
    play: '播放录像带',
    cont: '继续',
    zoneLoading: '加载中',
    levels: '选关（测试用）',
    levelsBack: '返回',
    places: { store: '商店', lobby: '大厅', a2: '楼梯间', gallery: '白色画廊', house: '房子', pits: '坑洞区', copy: '复制品' },
    resume: '继续',
    restart: '倒带至上一个标记',
    quit: '退出录像带',
    settings: '设置',
    credits: '制作信息',
    language: '语言',
    langName: '中文',
    sensitivity: '鼠标灵敏度',
    invert: '反转鼠标 Y 轴',
    volume: '音量',
    brightness: '亮度',
    on: '开',
    off: '关',
    back: '返回',
    loading: '正在载入录像带',
    clickToStart: '点击继续',
    headphones: '建议佩戴耳机。含闪烁画面与突然的巨响。',
    controls: '鼠标 视角 · W A S D 移动 · SHIFT 奔跑 · C 蹲下 · F 摄像机补光灯 · E 互动 · 鼠标右键 变焦 · ESC 暂停',
    hintMove: 'W A S D  移动      鼠标  环顾',
    hintMoveDrag: 'W A S D  移动      按住鼠标左键拖动  环顾',
    hintRun: 'SHIFT  奔跑      C  蹲下',
    hintLight: 'F  摄像机补光灯',
    hintListen: '站着别动，听。',
    hintZoom: '鼠标右键  变焦',
    wallMap: { line: '红绳', tv: '电视?', dark: '黑', door: '门?', here: '营地' },
    galleryMap: { yard: '院子', noway: '进不去', cellar: '地下室', hole: '洞', me: '我', exit: '安全出口', dont: '别走', up: '往上的' },
    boardMap: { hall: '柱子（黑）', sticks: '我的荧光棒', pits: '坑', door: '绿门？', chute: '滑道', offices: '办公室',
      you: '你在这', street: '街', house: '不是他们', rope: '绳子是我的', rope2: '爬不上去' },
    missing: ['寻人', '西奥·林德奎斯特', '24岁 · 185cm · 棕发 · 戴眼镜', '最后一次出现：上夜班时，', 'Halvorsen家居店，', '1994年3月8日 星期二', '有任何消息请致电', '555-0143'],
    hintFrame: '鼠标右键  变焦（取景）',
    wallWriting: {
      big: ['别回答它', '数灯'],
      red: ['它会学\n你的声音'],
      scratch: ['我先到的'],
      words: ['不', '又来了', '48', '为什么', '别', '嗡嗡', '还在', '第9天', '第30天?', '听', '安静', '对不起',
        '门原来在这', '它在看灯', '不是真的', '数', '||||  ||', '睡觉', '别跑', '西', '以前挺好的', '它们挪了', '家', '不'],
      scrawl: [
        ['就算听着像', '你认识的人', '尤其是那种时候'],
        ['有嗡嗡声是好事', '嗡嗡声停了就躲', '~~跑~~ 躲'],
        ['47', '~~48~~ 47', '46??', '它们会挪地方'],
        ['待在有嗡嗡声的地方', '它讨厌那个声音'],
      ],
      floor: ['它来了', '就往下'],
    },
    hintCrack: 'C  蹲下  ·  挤过去',
    hintChase: 'SHIFT  快跑。跟着蓝色胶带找到那道缝',
    read: '阅读',
    open: '推开',
    locked: '锁着',
    take: '拿走',
    flip: '按开关',
    pull: '拉灯绳',
    play: '播放',
    stop: '停',
    switchOff: '关掉',
    watch: '看',
    look: '往里看',
    search: '翻找',
    grab: '抓住',
    crawl: '钻进去',
    unlatch: '打开',
    study: '看看',
    push: '推开',
    listen: '听',
    answer: '接电话',
    close: 'E / ESC  关闭',
    readHint: 'E  放下      鼠标  移动纸张      右键  拿近      Q  文字',
    transcriptClose: 'Q  收起文字',
    pauseOsd: 'PAUSE',
    playOsd: 'PLAY',
    rewOsd: 'REW',
    noSignal: 'NO SIGNAL',
    batteryLow: 'BATTERY',
    lockLost: '点击画面继续',
    scrollCue: 'W / S · 滚轮  翻看',
    noWebGL: '这盘录像带需要 WebGL 2。请在浏览器设置里打开硬件加速，或者换一个浏览器。',
    creditsText: `<b>后室：遗失的录像带</b><br>受 Kane Pixels《The Backrooms》（伪纪录片系列）启发的同人游戏。
      故事、角色与代码均为原创；与 Kane Parsons 及 A24 无关。<br><br>
      渲染：three.js · 光照：Blender Cycles 烘焙 · 材质：ambientCG（CC0）· 字体：VT323、Reenie Beanie、Caveat、龙藏体 Long Cang（SIL OFL）<br>
      所有音效均为来自 Freesound.org 的真实录音，依 CC0 或 CC BY 4.0 许可使用
      （仅做了截取、修剪、音量匹配与循环处理，其他改动见 AUDIO_CREDITS.md）。`,
    soundsHead: '音效',
    notes: {
      camp_note: {
        head: '笔记本上撕下来的一页，折了两折',
        hand: `周二？周三？表第二天就停了

你能看到这张纸，说明你也是这么掉进来的。对不起。别找你进来的地方了，已经没了

红线是从这儿拴的，一直放到线轴用完。线头那边有扇门，真门，消防门，EXIT灯亮着。阿丹找到的，可就是打不开

- 灯一直嗡嗡响。哪天突然没声了，别停，接着走
- 有人喊你，那~~不是~~ **绝对不是**我们的人。它会学人说话，别过去
- 它很高。墙上那种窄缝它钻不进去，看到缝就__往里钻__
- 它要是在后面追，别跑长直走廊，拐弯
- 摄像机灯能不开就不开，我觉得它看得见光

阿丹拿第二卷线去标后面的路了，走了6个钟头了。我去找他
>>M.`,
        body: `周二？周三？表第二天就停了

你能看到这张纸，说明你也是这么掉进来的。对不起。别找你进来的地方了，已经没了

红线是从这儿拴的，一直放到线轴用完。线头那边有扇门，真门，消防门，EXIT灯亮着。阿丹找到的，可就是打不开

- 灯一直嗡嗡响。哪天突然没声了，别停，接着走
- 有人喊你，那不是 绝对不是我们的人。它会学人说话，别过去
- 它很高。墙上那种窄缝它钻不进去，看到缝就往里钻
- 它要是在后面追，别跑长直走廊，拐弯
- 摄像机灯能不开就不开，我觉得它看得见光

阿丹拿第二卷线去标后面的路了，走了6个钟头了。我去找他
— M.`,
      },
      cut_note: {
        head: '一张卡片，用胶带粘在地毯上',
        hand: `**线在这儿断了**
不是我们弄的，断口像被咬过

后面的路阿丹在地上贴了蓝胶带箭头，到门跟前就没了，之后找红色的EXIT灯

门是锁着的，电磁锁，一直在嗡嗡响。跟灯是一路电？？

快到的地方墙上有条缝，它进不去`,
        body: `线在这儿断了
不是我们弄的，断口像被咬过

后面的路阿丹在地上贴了蓝胶带箭头，到门跟前就没了，之后找红色的EXIT灯

门是锁着的，电磁锁，一直在嗡嗡响。跟灯是一路电？？

快到的地方墙上有条缝，它进不去`,
      },
      lobby_camp: {
        head: '笔记本上撕下来的一页，折了两折',
        hand: `第3天？表停了

你要是看到这张纸，就是跟我们一样掉进来的。对不起。回去的路我们找过，没有

红绳是我们拉的，顺着走。阿丹先往前走了，说去看看到底通到哪。好像是今天早上的事。我去找他

要是有人叫你名字 ~~别~~ **千万别**答应

>>玛尔塔`,
        body: `第3天？表停了

你要是看到这张纸，就是跟我们一样掉进来的。对不起。回去的路我们找过，没有

红绳是我们拉的，顺着走。阿丹先往前走了，说去看看到底通到哪。好像是今天早上的事。我去找他

要是有人叫你名字 千万别答应

—— 玛尔塔`,
      },
      lobby_cut: {
        head: '卡片，用胶带粘在地毯上',
        hand: `**绳子在这断了**
不是我们弄的，断口像被咬的

阿丹的橙色插线从这个插座拉出去，不知道拉到哪了。我听见有电视在响

>>M`,
        body: `绳子在这断了
不是我们弄的，断口像被咬的

阿丹的橙色插线从这个插座拉出去，不知道拉到哪了。我听见有电视在响

—— M`,
      },
      fridge_note: {
        head: '卡片，压在冰箱贴下面',
        hand: `阿丹的带子在录像机里，看一下

门在黑屋子那边。找墙根那道红光，得侧着身子挤过去

别等我
>>M`,
        body: `阿丹的带子在录像机里，看一下

门在黑屋子那边。找墙根那道红光，得侧着身子挤过去

别等我
—— M`,
      },
      store_note: {
        head: '便笺纸，放在办公室桌上',
        hand: `给拍片的孩子——

后门没锁。想拍什么就拍，就是别把罩布掀了，拍卖行的人很讲究这个

地下室的灯一整个礼拜都不太行。桌子里有个手电，找找

你妈的杯子还在下面架子上，要的话拿走吧

>>格里

又：走的时候锁门。还有，下面最里头那面墙离远点，~~潮~~ 是软的，没人来看过`,
        body: `给拍片的孩子——

后门没锁。想拍什么就拍，就是别把罩布掀了，拍卖行的人很讲究这个

地下室的灯一整个礼拜都不太行。桌子里有个手电，找找

你妈的杯子还在下面架子上，要的话拿走吧

——格里

又：走的时候锁门。还有，下面最里头那面墙离远点，是软的，没人来看过`,
      },
      cache_note: {
        head: '笔记本上的一页，压在电池上',
        hand: `M
给你留了块电池，摄像机的灯太费电

我接着往绳子尽头外面走，路上贴箭头，你跟着找我

>>丹`,
        body: `M
给你留了块电池，摄像机的灯太费电

我接着往绳子尽头外面走，路上贴箭头，你跟着找我

—— 丹`,
      },
      marta_log: {
        head: '她的笔记本，摊开放在睡袋旁边',
        hand: `第4天？？表卡在2点10分不走了

- 在写满字那屋从地板掉下来的。3米？摔在一张床垫上。有人把床垫拖到洞底下的，上面的印子都是旧的
- 地下室。像谁家的地下室。锅炉还在烧。楼梯底下那个开关能用
- 楼上全是白的，灯都亮着。中间有个院子，有天光。进不去，每扇窗都试了
- 线用完了。红的没了

南边走廊尽头有个安全出口。是往**上**走的，不是出去。上面又是黄的，~~更旧~~ 壁纸不一样

没别的门了。阿丹肯定是从那走的。我也走

阿丹 - 箱子上留了1块电池，给你的`,
        body: `第4天？？表卡在2点10分不走了

- 在写满字那屋从地板掉下来的。3米？摔在一张床垫上。有人把床垫拖到洞底下的，上面的印子都是旧的
- 地下室。像谁家的地下室。锅炉还在烧。楼梯底下那个开关能用
- 楼上全是白的，灯都亮着。中间有个院子，有天光。进不去，每扇窗都试了
- 线用完了。红的没了

南边走廊尽头有个安全出口。是往上走的，不是出去。上面又是黄的，壁纸不一样

没别的门了。阿丹肯定是从那走的。我也走

阿丹 - 箱子上留了1块电池，给你的`,
      },
      marta_house: {
        head: '从书上撕下来的一页，折得很小，塞在她背包最上面',
        hand: `阿丹

本子用完了，这页是从他们书上撕的。这儿的书里一个字都没有，我翻了得有20本

客厅那个大钟是这儿唯一走着的钟。我觉得连钟点都是准的

那扇棕色的门有个锁眼。里面是条走廊，还有一小段楼梯。我在看的工夫有人从楼梯上去了。**不是你**，你走路不是那个样子

它在~~后面~~最里头那间屋里睡觉。我走到离它3米左右。它没动

包太响了，我不要了。我从棕色门前那个洞下去，下面有水，我听得见

__别把它弄醒__
>>M.`,
        body: `阿丹

本子用完了，这页是从他们书上撕的。这儿的书里一个字都没有，我翻了得有20本

客厅那个大钟是这儿唯一走着的钟。我觉得连钟点都是准的

那扇棕色的门有个锁眼。里面是条走廊，还有一小段楼梯。我在看的工夫有人从楼梯上去了。不是你，你走路不是那个样子

它在最里头那间屋里睡觉。我走到离它3米左右。它没动

包太响了，我不要了。我从棕色门前那个洞下去，下面有水，我听得见

别把它弄醒
—— M.`,
      },
      marta_t4: {
        head: '一张办公室的复印纸，折成四折，压在手提箱里一盘录像带上面',
        hand: `阿丹

我往回走的时候，9号坑上那块板子被我踩裂了。你要是在下面看到这张纸，就是因为这个。对不起

绳子是我的，拴在对面那个柜子上，我顺着它下来看看。爬不回去，试到手都没劲了也上不去。~~有一~~有一回有什么东西把我往上拽了一半，又松手了。我没看见是什么

那扇窗不是窗。外面有条街，一个人都没有。中间那栋房子里一直有人喊。它会学声音。**别过去**

电话是冲你响的。随它响去

我最后一盘带子在里面，给你的。我再去试试那根绳子
>>M.`,
        body: `阿丹

我往回走的时候，9号坑上那块板子被我踩裂了。你要是在下面看到这张纸，就是因为这个。对不起

绳子是我的，拴在对面那个柜子上，我顺着它下来看看。爬不回去，试到手都没劲了也上不去。有一回有什么东西把我往上拽了一半，又松手了。我没看见是什么

那扇窗不是窗。外面有条街，一个人都没有。中间那栋房子里一直有人喊。它会学声音。别过去

电话是冲你响的。随它响去

我最后一盘带子在里面，给你的。我再去试试那根绳子
—— M.`,
      },
      marta_last: {
        head: '一页从线圈本上撕下来的纸，压在盖着布的桌子上那台收音机底下，圆珠笔写的',
        hand: `阿丹

这里是那家店。又不是。它不知道开着灯的时候这家店是什么样子。你看那些沙发

收音机有时候能收到我。你要是在收音机里听到我，那是我。在别的地方听到我，**那不是我**

电视一关它就来。~~后~~后墙上员工门旁边有条缝。那扇门打不开，别在门上浪费时间。后面有个电话在响。往电话那边走

那边有扇防火门。我开过一次，下去了，又上来了。我也不知道我为什么又上来
>>M.`,
        body: `阿丹

这里是那家店。又不是。它不知道开着灯的时候这家店是什么样子。你看那些沙发

收音机有时候能收到我。你要是在收音机里听到我，那是我。在别的地方听到我，那不是我

电视一关它就来。后墙上员工门旁边有条缝。那扇门打不开，别在门上浪费时间。后面有个电话在响。往电话那边走

那边有扇防火门。我开过一次，下去了，又上来了。我也不知道我为什么又上来
—— M.`,
      },
    },
    endCard: `这盘录像带于 1997 年 3 月，在一栋空置办公楼的地下二层楼梯间被发现，距离它的主人最后一次被目击的地点 40 公里。

那个楼梯间的门，从 1981 年起就已从内侧用砖封死。

摄像机的主人至今下落不明。`,
    endChapter: '第一盘录像带 完',
    thanks: '感谢游玩。',
  },
};

export function detectLang() {
  try {
    const saved = localStorage.getItem('br_lang');
    if (saved === 'en' || saved === 'zh') return saved;
  } catch (e) {
    /* */
  }
  const l = (navigator.language || 'en').toLowerCase();
  return l.startsWith('zh') ? 'zh' : 'en';
}
