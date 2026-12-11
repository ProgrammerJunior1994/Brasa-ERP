import { defineConfig } from "nitro/config";

export default defineConfig({
  preset: "aws_amplify",
  awsAmplify: {
    runtime: "nodejs24.x",
  },
});
