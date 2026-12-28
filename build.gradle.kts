import org.jetbrains.intellij.platform.gradle.IntelliJPlatformType
import org.jetbrains.intellij.platform.gradle.TestFrameworkType

plugins {
    id("java")
    alias(libs.plugins.intellij.platform)
}

group = providers.gradleProperty("pluginGroup").get()
version = providers.gradleProperty("pluginVersion").get()

repositories {
    mavenCentral()
    intellijPlatform {
        defaultRepositories()
    }
}

dependencies {
    intellijPlatform {
        create(IntelliJPlatformType.IntellijIdeaCommunity, providers.gradleProperty("platformVersion").get())
        testFramework(TestFrameworkType.Platform)
    }
}

intellijPlatform {
    pluginConfiguration {
        name = providers.gradleProperty("pluginName")
        version = providers.gradleProperty("pluginVersion")
        ideaVersion {
            sinceBuild = providers.gradleProperty("pluginSinceBuild")
            untilBuild = providers.gradleProperty("pluginUntilBuild")
        }
        description = providers.gradleProperty("pluginDescription")
        changeNotes = """
            <ul>
              <li>1.1.0: Dracula-Colorful-inspired syntax rework — vivid, distinct hues per category (coral keywords, kelp strings, lantern numbers, bioluminescent cyan types, squid-violet functions, harpoon constants) at 7:1+ contrast, plus colorful selection, tabs, file colors, rainbow brackets and progress bars.</li>
              <li>Three nautical variants: Pequod Night, Nantucket Parchment, Ahab's Storm.</li>
              <li>Full UI themes and matching editor schemes for Java, Kotlin, Python, JS/TS, Rust, Go, JSON, YAML, Markdown, XML/HTML and SQL.</li>
              <li>Original engraved whale and chart SVG artwork, console/ANSI, diff, merge, debugger and VCS colours.</li>
            </ul>
        """.trimIndent()
    }

    publishing {
        token = providers.environmentVariable("PUBLISH_TOKEN")
    }

    pluginVerification {
        ides {
            ide(IntelliJPlatformType.IntellijIdeaCommunity, providers.gradleProperty("platformVersion").get())
        }
    }
}

java {
    toolchain {
        languageVersion.set(JavaLanguageVersion.of(21))
    }
}

tasks {
    withType<JavaCompile> {
        options.encoding = "UTF-8"
    }
    wrapper {
        gradleVersion = "8.10.2"
        distributionType = Wrapper.DistributionType.BIN
    }
    buildSearchableOptions {
        enabled = false
    }
}
