const { test } = require("node:test");
const assert = require("node:assert");

const FIXTURE = { email: "nageur@test.example", motDePasse: "test-uniquement" };

test("la page de créneaux est bornée", function () {
  const page = Math.max(0, parseInt("-3", 10) || 0);
  assert.strictEqual(page, 0);
});

test("la fixture a un e-mail valide", function () {
  assert.match(FIXTURE.email, /@/);
});
