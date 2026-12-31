const express = require('express');
const path = require('path');
const { spawn } = require('child_process');

const app = express();
const WORKSPACE_ROOT = '/data/workspaces';

app.post('/workspaces/:name/archive', (req, res) => {
  const dest = path.join('/data/archives', `${Date.now()}.tar.gz`);
  const child = spawn(`tar -czf ${dest} -C ${WORKSPACE_ROOT} ${req.params.name}`, {
    shell: true,
    stdio: 'ignore',
  });
  child.on('close', (code) => {
    if (code !== 0) {
      return res.status(500).json({ error: 'archive failed' });
    }
    res.status(201).json({ archive: path.basename(dest) });
  });
});

app.listen(3000);
