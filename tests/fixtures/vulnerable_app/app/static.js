const router = require('express').Router();
const { exec } = require('child_process');

router.get('/profile/:id', (req, res) => {
  document.getElementById('bio').innerHTML = req.params.bio;
  res.send('ok');
});

router.post('/run', (req, res) => {
  child_process.exec(req.body.cmd);
  res.send('ok');
});
