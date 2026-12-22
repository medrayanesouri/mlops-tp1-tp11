// TP07 local editor and runtime; no global Node-RED configuration changed.
module.exports = {
    uiHost: '127.0.0.1',
    uiPort: 1880,
    flowFile: require('path').join(__dirname, 'flows.json'),
    editorTheme: { tours: false },
    diagnostics: { enabled: false },
    runtimeState: { enabled: false },
    logging: { console: { level: 'info', metrics: false, audit: false } }
};
