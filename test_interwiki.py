import unittest
from unittest.mock import Mock

from AutoToraen import BotSession


class InterwikiTests(unittest.TestCase):
    def check_conversion(self, text, expected):
        bot = Mock(spec=BotSession)
        bot.makepagelist.side_effect = [["Test page"], None]
        bot.readpage.return_value = text
        BotSession.interwiki(bot)
        if text == expected:
            bot.editpage.assert_not_called()
        else:
            bot.editpage.assert_called_once_with(
                "Test page", expected, "Converting external links to interwiki links."
            )

    def test_bare_urls(self):
        self.check_conversion(
            "https://wiki.guildwars.com/wiki/Fireball#Notes and http://guildwiki.fandom.com/Water\n"
            "https://gwpvx.fandom.com/Build:Example https://wiki.fbgmguild.com/Guide",
            "[[gww:Fireball#Notes]] and [[gw:Water]]\n[[Build:Example]] [[scw:Guide]]",
        )

    def test_mixed_links_and_repeated_labels(self):
        self.check_conversion(
            "https://wiki.guildwars.com/wiki/One, [https://guildwiki.fandom.com/Two see here] "
            "[https://wiki.guildwars.com/wiki/Three see here].",
            "[[gww:One]], [[gw:Two|see here]] [[gww:Three|see here]].",
        )

    def test_punctuation(self):
        self.check_conversion(
            "See (https://wiki.guildwars.com/wiki/Fireball_(skill)).",
            "See ([[gww:Fireball_(skill)]]).",
        )

    def test_skip_non_article_links_and_literal_text(self):
        url = "https://gwpvx.fandom.com/Example"
        text = (
            "https://example.org/Test https://gwpvx.fandom.com/api.php?action=query "
            "[https://gwpvx.fandom.com/index.php?title=Page&action=edit edit]\n"
            f"<!-- {url} --> <nowiki>{url}</nowiki> [[Page|{url}]] [{url}]"
        )
        self.check_conversion(text, text)

    def test_wiki_paths_and_local_namespaces(self):
        self.check_conversion(
            "*https://gwpvx.fandom.com/wiki/Build:One\n"
            "https://guildwiki.fandom.com/wiki/Two https://gwpvx.fandom.com/wiki/Category:Three",
            "*[[Build:One]]\n[[gw:Two]] [[:Category:Three]]",
        )

    def test_keep_parameters_and_unsupported_domains(self):
        text = (
            "https://wiki.guildwars.com/wiki/One?oldid=123 "
            "https://gwpvx.fandom.com.example.org/Two "
            "https://wiki.guildwars.com/api.php [https://gwpvx.fandom.com/ Three]"
        )
        self.check_conversion(text, text)

    def test_nested_templates_keep_their_url_arguments(self):
        self.check_conversion(
            "{{cite web|title={{lang|en|One}}|url= https://wiki.guildwars.com/wiki/One}} "
            "https://wiki.guildwars.com/wiki/Two",
            "{{cite web|title={{lang|en|One}}|url= https://wiki.guildwars.com/wiki/One}} "
            "[[gww:Two]]",
        )

    def test_emphasis_and_apostrophes_in_titles(self):
        self.check_conversion(
            "''See https://wiki.guildwars.com/wiki/Fireball''. "
            "'''https://WIKI.GUILDWARS.COM/wiki/Wolf's_Bite'''",
            "''See [[gww:Fireball]]''. '''[[gww:Wolf's_Bite]]'''",
        )

    def test_converted_links_need_no_edit(self):
        text = "[[gww:One]], [[gw:Two|see here]] [[Build:Example]]"
        self.check_conversion(text, text)
