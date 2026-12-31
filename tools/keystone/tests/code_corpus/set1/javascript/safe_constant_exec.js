const { exec, execSync } = require("child_process");

function version() {
  return execSync("git rev-parse HEAD").toString().trim();
}

function diskUsage(callback) {
  const command = "df -h";
  exec(command, callback);
}

module.exports = { version, diskUsage };
