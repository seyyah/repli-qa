const { defineConfig } = require("cypress");

module.exports = defineConfig({
  e2e: {
    baseUrl: "http://127.0.0.1:8000",
    specPattern: "cypress/e2e/**/*.cy.js",
    supportFile: false,
    viewportWidth: 1280,
    viewportHeight: 720,
    defaultCommandTimeout: 8000,
    scrollBehavior: "center",
    setupNodeEvents(on) {
      // Kayıt penceresini büyüt: uygulama videoda %100 ölçekte görünsün
      on("before:browser:launch", (browser, launchOptions) => {
        if (browser.name === "electron") {
          launchOptions.preferences.width = 1920;
          launchOptions.preferences.height = 1080;
        }
        return launchOptions;
      });
    },
  },
  video: true,
  videoCompression: false,
  screenshotOnRunFailure: false,
});
