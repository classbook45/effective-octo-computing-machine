#include <Geode/Geode.hpp>
#include <dankmeme.argon/argon.hpp>
#include <Geode/modify/MenuLayer.hpp>

using namespace geode::prelude;

class $modify(AuthenticationTestingMenuLayer, MenuLayer) {
    bool init() {
        if (!MenuLayer::init()) {
            return false;
        }

        auto menu = this->getChildByID("main-menu");
        if (!menu) {
            log::warn("Authentication Testing: main-menu node was not found");
            return true;
        }

        auto authButton = CCMenuItemSpriteExtra::create(
            ButtonSprite::create("GD Auth"),
            this,
            menu_selector(AuthenticationTestingMenuLayer::onTestAuth)
        );
        authButton->setID("authentication-testing-auth");
        authButton->setPosition({0.f, -135.f});
        menu->addChild(authButton);

        auto linkButton = CCMenuItemSpriteExtra::create(
            ButtonSprite::create("Link Discord"),
            this,
            menu_selector(AuthenticationTestingMenuLayer::onLinkDiscord)
        );
        linkButton->setID("authentication-testing-discord-link");
        linkButton->setPosition({0.f, -175.f});
        menu->addChild(linkButton);

        auto statusButton = CCMenuItemSpriteExtra::create(
            ButtonSprite::create("Discord Status"),
            this,
            menu_selector(AuthenticationTestingMenuLayer::onDiscordStatus)
        );
        statusButton->setID("authentication-testing-discord-status");
        statusButton->setPosition({0.f, -215.f});
        menu->addChild(statusButton);

        return true;
    }

    void onTestAuth(CCObject*) {
        async::spawn(argon::startAuth(), [](Result<std::string> result) {
            if (result.isOk()) {
                // Argon access tokens are short-lived. Never store or log them.
                auto token = std::move(result).unwrap();
                (void)token;
                FLAlertLayer::create(
                    "Authentication Testing",
                    "Argon authentication succeeded. The temporary token was discarded.",
                    "OK"
                )->show();
            } else {
                auto error = std::move(result).unwrapErr();
                FLAlertLayer::create(
                    "Authentication Failed",
                    error.c_str(),
                    "OK"
                )->show();
            }
        });
    }

    void onLinkDiscord(CCObject*) {
        async::spawn(argon::discord::link(), [](Result<std::string> result) {
            if (result.isOk()) {
                auto url = std::move(result).unwrap();
                geode::utils::web::openLinkInBrowser(url);
                FLAlertLayer::create(
                    "Discord Linking",
                    "Finish authorization in your browser, then return to Geometry Dash and check the link status.",
                    "OK"
                )->show();
            } else {
                auto error = std::move(result).unwrapErr();
                FLAlertLayer::create(
                    "Discord Linking Failed",
                    error.c_str(),
                    "OK"
                )->show();
            }
        });
    }

    void onDiscordStatus(CCObject*) {
        async::spawn(argon::discord::getLinkState(), [](auto result) {
            if (!result.isOk()) {
                auto error = std::move(result).unwrapErr();
                FLAlertLayer::create(
                    "Discord Status",
                    error.c_str(),
                    "OK"
                )->show();
                return;
            }

            auto linked = std::move(result).unwrap();
            if (!linked) {
                FLAlertLayer::create(
                    "Discord Status",
                    "No Discord account is linked to this Argon account.",
                    "OK"
                )->show();
                return;
            }

            auto username = linked->username.value_or("Unknown username");
            auto message = fmt::format("Linked Discord account: {}", username);
            FLAlertLayer::create(
                "Discord Status",
                message.c_str(),
                "OK"
            )->show();
        });
    }
};
