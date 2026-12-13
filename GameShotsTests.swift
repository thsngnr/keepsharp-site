import XCTest

/// One screenshot per game, a moment after Start, for the keepsharp.app game pages.
/// Skipped unless KS_GAME_SHOT_DIR is set. KS_LANG picks the language.
@MainActor
final class GameShotsTests: XCTestCase {
    func testEveryGame() throws {
        let env = ProcessInfo.processInfo.environment
        guard let dir = env["KS_GAME_SHOT_DIR"], !dir.isEmpty else { throw XCTSkip("Set KS_GAME_SHOT_DIR") }
        continueAfterFailure = true
        let out = URL(fileURLWithPath: dir, isDirectory: true)
        try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)
        var langArgs: [String] = []
        if let lang = env["KS_LANG"], !lang.isEmpty {
            langArgs = ["-AppleLanguages", "(\(lang))", "-AppleLocale", env["KS_LOCALE"] ?? lang]
        }
        for game in HomeNavigation.allGames {
            let app = XCUIApplication()
            app.launchArguments = ["-uiTesting", "-screenshotDemo"] + langArgs
            app.launch()
            guard app.buttons["category.memory"].waitForExistence(timeout: 15) else { continue }
            let category = app.buttons["category.\(HomeNavigation.categoryOfGame[game] ?? "")"]
            var swipes = 0
            while !(category.exists && category.isHittable) && swipes < 10 { app.swipeUp(); swipes += 1 }
            guard category.exists else { continue }
            category.tap()
            let tile = app.buttons["gameTile.\(game)"]
            // Letter games don't exist in some languages.
            guard tile.waitForExistence(timeout: 6) else { continue }
            swipes = 0
            while !tile.isHittable && swipes < 10 { app.swipeUp(); swipes += 1 }
            tile.tap()
            let start = app.buttons["game.start"]
            guard start.waitForExistence(timeout: 10) else { continue }
            start.tap()
            Thread.sleep(forTimeInterval: 2.5)
            let data = XCUIScreen.main.screenshot().pngRepresentation
            try? data.write(to: out.appendingPathComponent("\(game).png"))
            app.terminate()
        }
    }
}
