const router = require('express').Router();
const { execFile } = require('child_process');

function authenticate(req, res, next) {
  next();
}

router.get('/profile/:id', authenticate, (req, res) => {
  document.getElementById('bio').textContent = req.params.bio;
  res.send('ok');
});

router.post('/run', authenticate, (req, res) => {
  execFile('ls', [req.body.arg]);
  res.send('ok');
});
