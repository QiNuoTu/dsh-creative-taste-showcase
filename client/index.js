/* Browser half shaped after dsh-ops: one row, plugins.row.config, nested Config, form.mutate. */
window.__ModuleLoader__.load({
  id: 'dsh-creative-taste-showcase',
  factory: function (require) {
    var module = { exports: {} };
    var exports = module.exports;
    var React = require('react');

    var PACKAGE = 'dsh-creative-taste-showcase';
    var NS = 'creativeTasteSuite';
    var ROW = 'creative-taste-suite';

    // The host hands row configs to client slots through configForms scopes.
    // A scope exposes getSnapshot/subscribe/mutate; the old props.form path was
    // never supplied by the Plugins page, so the settings panel never opened.
    function snapshot(form) {
      return form && typeof form.getSnapshot === 'function' ? form.getSnapshot() : undefined;
    }

    // configForms may arrive after the slot is registered (or under a different
    // entry id), so the slot injects this stable holder instead of a snapshot.
    var scopeHolder = { current: undefined, listeners: [] };
    function setScope(scope) {
      scopeHolder.current = scope;
      scopeHolder.listeners.slice().forEach(function (fn) { fn(); });
    }
    function useScope() {
      var s = React.useState(scopeHolder.current);
      React.useEffect(function () {
        scopeHolder.listeners.push(s[1]);
        return function () {
          scopeHolder.listeners = scopeHolder.listeners.filter(function (fn) { return fn !== s[1]; });
        };
      }, []);
      return s[0];
    }

    var COMPONENTS = [
      { id: 'game-dev-taste', title: { zh: '游戏开发审美', en: 'Game art' }, fields: [
        { key: 'enabled', type: 'boolean', default: true }, { key: 'styleFamily', type: 'string', default: '' },
        { key: 'paletteLimit', type: 'number', default: 16 }, { key: 'goldenSample', type: 'string', default: 'assets/golden-sample.png' },
        { key: 'extraRules', type: 'string', default: '' },
      ] },
      { id: 'pixel-art-taste', title: { zh: '自绘像素画', en: 'Pixel art' }, fields: [
        { key: 'enabled', type: 'boolean', default: true }, { key: 'styleFamily', type: 'string', default: '' },
        { key: 'paletteLimit', type: 'number', default: 8 }, { key: 'gridSize', type: 'number', default: 32 },
        { key: 'zoomLevels', type: 'string', default: '1,2,4' }, { key: 'extraRules', type: 'string', default: '' },
      ] },
      { id: 'pixel-character-aesthetics', title: { zh: '像素人物造型', en: 'Characters' }, fields: [
        { key: 'enabled', type: 'boolean', default: true }, { key: 'canvasWidth', type: 'number', default: 48 },
        { key: 'canvasHeight', type: 'number', default: 64 }, { key: 'headBodyRatio', type: 'number', default: 4.7 },
        { key: 'accentBudgetPct', type: 'number', default: 5 }, { key: 'extraRules', type: 'string', default: '' },
      ] },
      { id: 'pixel-frame-animation', title: { zh: '像素帧动画', en: 'Animation' }, fields: [
        { key: 'enabled', type: 'boolean', default: true }, { key: 'frameCount', type: 'number', default: 8 },
        { key: 'canvasSize', type: 'number', default: 32 }, { key: 'frameDurationMs', type: 'number', default: 110 },
        { key: 'maxStepPx', type: 'number', default: 1 }, { key: 'volumeDriftPct', type: 'number', default: 8 },
        { key: 'extraRules', type: 'string', default: '' },
      ] },
      { id: 'pixel-rpg-assets', title: { zh: 'RPG 像素素材', en: 'RPG assets' }, fields: [
        { key: 'enabled', type: 'boolean', default: true }, { key: 'baseColors', type: 'number', default: 16 },
        { key: 'accentColors', type: 'number', default: 2 }, { key: 'tileSize', type: 'number', default: 32 },
        { key: 'outlineColor', type: 'string', default: '#1A1A22' }, { key: 'backgroundColor', type: 'string', default: '#26262E' },
        { key: 'extraRules', type: 'string', default: '' },
      ] },
      { id: 'procedural-audio-taste', title: { zh: '程序生成音频', en: 'Audio' }, fields: [
        { key: 'enabled', type: 'boolean', default: true }, { key: 'soundFamily', type: 'string', default: '' },
        { key: 'lufsTarget', type: 'number', default: -16 }, { key: 'truePeakDb', type: 'number', default: -1 },
        { key: 'seed', type: 'number', default: 42 }, { key: 'reverbTailMs', type: 'number', default: 380 },
        { key: 'extraRules', type: 'string', default: '' },
      ] },
    ];

    var zh = {
      summary: '六个审美组件的开关与参数，保存在本组件配置中',
      save: '保存', saving: '保存中…', saved: '已保存', rejected: '保存被拒绝', reset: '重置',
      unavailable: '配置尚未就绪', loading: '正在读取配置', invalid: '输入无效',
      noScope: '配置服务未连接（请刷新插件页或重启 DSH）',
      enabled: '启用', hint: '每个卡片对应一个技能；关闭开关只停用该技能。',
      styleFamily: '强制风格家族', paletteLimit: '色板上限（色）', goldenSample: '黄金样本路径',
      gridSize: '基准网格（px）', zoomLevels: '允许的整数放大倍率', canvasWidth: '画布宽（px）',
      canvasHeight: '画布高（px）', headBodyRatio: '头身比', accentBudgetPct: '点睛色占比上限（%）',
      frameCount: '循环帧数', canvasSize: '画布边长（px）', frameDurationMs: '单帧时长（ms）',
      maxStepPx: '相邻帧最大步长（px）', volumeDriftPct: '体积波动上限（%）',
      baseColors: '基础色数', accentColors: '点缀色数', tileSize: '基准格边长（px）',
      outlineColor: '描边色', backgroundColor: '背景色', soundFamily: '强制声音家族',
      lufsTarget: '响度目标（LUFS）', truePeakDb: 'True Peak 上限（dBTP）',
      seed: '可复现随机种子', reverbTailMs: '混响尾长（ms）', extraRules: '追加规则（逐行）',
    };
    var en = {
      summary: 'Toggles and parameters for the six taste components, stored in this row',
      save: 'Save', saving: 'Saving...', saved: 'Saved', rejected: 'Save rejected', reset: 'Reset',
      unavailable: 'Configuration is unavailable', loading: 'Loading configuration', invalid: 'Invalid value',
      noScope: 'Settings service not connected (refresh the Plugins page or restart DSH)',
      enabled: 'Enabled', hint: 'Each card is one skill; the switch disables only that skill.',
      styleFamily: 'Forced style family', paletteLimit: 'Palette limit', goldenSample: 'Golden sample path',
      gridSize: 'Base grid (px)', zoomLevels: 'Integer zoom levels', canvasWidth: 'Canvas width (px)',
      canvasHeight: 'Canvas height (px)', headBodyRatio: 'Head-to-body ratio', accentBudgetPct: 'Accent budget (%)',
      frameCount: 'Loop frames', canvasSize: 'Canvas size (px)', frameDurationMs: 'Frame duration (ms)',
      maxStepPx: 'Max step per frame (px)', volumeDriftPct: 'Volume drift limit (%)',
      baseColors: 'Base colors', accentColors: 'Accent colors', tileSize: 'Tile size (px)',
      outlineColor: 'Outline color', backgroundColor: 'Background color', soundFamily: 'Forced sound family',
      lufsTarget: 'Loudness target (LUFS)', truePeakDb: 'True Peak limit (dBTP)', seed: 'Reproducible seed',
      reverbTailMs: 'Reverb tail (ms)', extraRules: 'Extra rules (one per line)',
    };

    function read(raw) {
      var out = {};
      COMPONENTS.forEach(function (comp) {
        var section = raw && raw[comp.id] && typeof raw[comp.id] === 'object' ? raw[comp.id] : {};
        out[comp.id] = {};
        comp.fields.forEach(function (field) {
          var value = section[field.key];
          if (value && typeof value.get === 'function') value = value.get();
          out[comp.id][field.key] = value === undefined ? field.default : value;
        });
      });
      return out;
    }

    function useEditor(form, t) {
      var snap = snapshot(form);
      var refreshState = React.useReducer(function (n) { return n + 1; }, 0);
      React.useEffect(function () {
        if (!form || typeof form.subscribe !== 'function') return;
        return form.subscribe(refreshState[1]);
      }, [form]);
      var d = React.useState(function () { return read(snap?.value ?? {}); });
      var draft = d[0], setDraft = d[1];
      var b = React.useState(function () { return snap?.value ?? {}; });
      var baseline = b[0], setBaseline = b[1];
      var r = React.useState(snap?.revision);
      var revision = r[0], setRevision = r[1];
      var dirtyState = React.useState(false), dirty = dirtyState[0], setDirty = dirtyState[1];
      var busyState = React.useState(false), busy = busyState[0], setBusy = busyState[1];
      var noticeState = React.useState(''), notice = noticeState[0], setNotice = noticeState[1];
      var ready = snap?.status === 'ready' && snap?.writable !== false;
      React.useEffect(function () {
        if (!dirty) {
          setDraft(read(snap?.value ?? {}));
          setBaseline(snap?.value ?? {});
          setRevision(snap?.revision);
        }
      }, [snap?.revision, snap?.status, dirty]);
      var edit = function (value) { setDraft(value); setDirty(true); setNotice(''); };
      var reset = function () {
        setDraft(read(snap?.value ?? {})); setBaseline(snap?.value ?? {});
        setRevision(snap?.revision); setDirty(false); setNotice('');
      };
      var save = async function (ops) {
        if (!form || !ready || busy || revision === undefined) return;
        setBusy(true); setNotice('');
        try {
          var ok = await form.mutate(ops, revision);
          setNotice(ok ? t('saved') : t('rejected'));
          if (ok) setDirty(false);
        } catch (error) { setNotice(String(error)); }
        finally { setBusy(false); }
      };
      return { draft: draft, baseline: baseline, revision: revision, ready: ready, dirty: dirty, busy: busy,
        notice: notice, edit: edit, reset: reset, save: save };
    }

    function operations(draft, baseline) {
      var ops = [];
      var base = read(baseline);
      COMPONENTS.forEach(function (comp) {
        comp.fields.forEach(function (field) {
          var value = draft[comp.id][field.key];
          if (value !== base[comp.id][field.key]) {
            ops.push({ op: 'set', path: [comp.id, field.key], value: value });
          }
        });
      });
      return ops;
    }

    function Configuration(props) {
      var t = props.t;
      var form = props.formRef ? props.formRef.current : undefined;
      useScope();
      var editor = useEditor(form, t);
      if (props.view === 'summary') return t('summary');
      if (!form) return t('noScope');
      if (!editor.ready) {
        var st = snapshot(form)?.status;
        return t(st === 'loading' ? 'loading' : 'unavailable') + ' (' + String(st ?? 'unknown') + ')';
      }
      var set = function (id, key, value) {
        var next = {};
        COMPONENTS.forEach(function (c) { next[c.id] = Object.assign({}, editor.draft[c.id]); });
        next[id][key] = value;
        editor.edit(next);
      };
      var cards = COMPONENTS.map(function (comp) {
        var fields = comp.fields.filter(function (f) { return f.key !== 'enabled'; }).map(function (field) {
          var id = comp.id + '-' + field.key;
          var value = editor.draft[comp.id][field.key];
          return React.createElement('div', { key: id, className: 'cts-field' },
            React.createElement('label', { htmlFor: id }, t(field.key)),
            React.createElement('input', {
              id: id,
              type: field.type === 'number' ? 'number' : 'text',
              value: value === undefined || value === null ? '' : value,
              disabled: editor.busy || editor.draft[comp.id].enabled === false,
              onChange: function (e) {
                set(comp.id, field.key, field.type === 'number' ? Number(e.target.value) : e.target.value);
              },
            }));
        });
        var title = comp.title.zh;
        return React.createElement('section', { key: comp.id, className: 'cts-card' },
          React.createElement('div', { className: 'cts-head' },
            React.createElement('h4', null, title),
            React.createElement('label', null,
              React.createElement('input', {
                type: 'checkbox', checked: editor.draft[comp.id].enabled !== false,
                disabled: editor.busy,
                onChange: function (e) { set(comp.id, 'enabled', e.target.checked); },
              }), ' ', t('enabled'))),
          fields);
      });
      return React.createElement('form', { className: 'cts-settings', onSubmit: function (e) {
        e.preventDefault();
        void editor.save(operations(editor.draft, editor.baseline));
      } },
        React.createElement('p', { className: 'cts-hint' }, t('hint')),
        cards,
        React.createElement('div', { className: 'cts-actions' },
          React.createElement('button', { type: 'submit', disabled: editor.busy || !editor.dirty }, t(editor.busy ? 'saving' : 'save')),
          React.createElement('button', { type: 'button', disabled: editor.busy, onClick: editor.reset }, t('reset')),
          editor.notice ? React.createElement('span', { role: 'status' }, editor.notice) : null));
    }

    // configForms is a soft injection: listing it as a module-level dependency
    // would keep this browser half pending on hosts that do not provide it.
    exports.inject = ['slots', 'locale'];
    exports.apply = function (ctx) {
      ctx.effect(function () { return ctx.locale.register(NS, { zh: zh, en: en }); }, 'creative-suite: dictionaries');
      ctx.effect(function () {
        var style = document.createElement('style');
        style.dataset.creativeTasteSuite = 'true';
        style.textContent =
          '.cts-settings{display:flex;flex-direction:column;gap:12px}.cts-hint{opacity:.7;font-size:12px}' +
          '.cts-card{border:1px solid #4A4A55;padding:12px;background:#252B3B}.cts-head{display:flex;justify-content:space-between;align-items:center}' +
          '.cts-head h4{margin:0;color:#E8B84B}.cts-field{display:flex;gap:8px;align-items:center;margin:6px 0}' +
          '.cts-field label{min-width:180px}.cts-field input{padding:4px 6px;background:#1A1A22;color:#C7D6A0;border:1px solid #777581}' +
          '.cts-actions{display:flex;gap:8px;align-items:center}.cts-actions button{padding:6px 12px;cursor:pointer}';
        document.head.append(style);
        return function () { style.remove(); };
      }, 'creative-suite: styles');
      ctx.slots.inject('plugins.row.config', function () {
        return ctx.slots.register({
          name: 'plugins.row.config',
          key: PACKAGE + '#' + ROW,
          locale: NS,
          inject: function () { return { formRef: scopeHolder }; },
        }, Configuration);
      });
      ctx.inject(['configForms'], function (services) {
        var forms = services.configForms;
        var bind = function (served) {
          var names = [ROW, PACKAGE];
          if (served && typeof served.has === 'function') names = names.filter(function (n) { return served.has(n); });
          else if (Array.isArray(served) && served.length) names = names.filter(function (n) { return served.indexOf(n) >= 0; });
          for (var i = 0; i < names.length; i++) {
            var scope = forms.get(names[i]);
            if (scope && typeof scope.getSnapshot === 'function') { setScope(scope); return; }
          }
        };
        if (typeof forms.whileServed === 'function') {
          ctx.effect(function () { return forms.whileServed([ROW, PACKAGE], bind); }, 'creative-suite: served namespaces');
        } else {
          bind();
        }
      });
      ctx.inject(['settingsScope'], function (services) {
        if (scopeHolder.current) return;
        var ss = services.settingsScope;
        if (ss && typeof ss.bind === 'function') setScope(ss.bind({ namespace: ROW }));
      });
    };
    return module.exports;
  },
});
