const { port, dbHost } = require("./config");
const validated = validateEnv(["PORT", "DB_HOST"]);
