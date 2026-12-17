function SetHighlightLabel() {
    if($("nav.menu-options li a.enable-highlight") && $("nav.menu-options li a.enable-highlight").length > 0)
    {
        var highlightLabel = 'Show';
        if ($("nav.menu-options li a.enable-highlight").hasClass('enabled')) { highlightLabel = 'Hide'; };
        $("nav.menu-options li a.enable-highlight")[0].innerHTML = '<em class="fa fa-pencil"></em> ' + highlightLabel + ' Highlight';
    }
}

function ToggleHighlight() {
    if (typeof (Storage) !== "undefined") {
        if (sessionStorage.highlight != "enabled") {
            sessionStorage.highlight = "enabled";
        } else {
            sessionStorage.highlight = "";
        };
    }
    $("nav.menu-options li a.enable-highlight").toggleClass('enabled');
    var content = $("span#content");
    if (content) {
        content.toggleClass("highlight");
    }
    var langarea = $("span.item-languagearea");
    if (langarea) {
        langarea.toggleClass("highlight");
    }
    var newitem = $("table.item-table tbody tr.newitem");
    if (newitem) {
        newitem.toggleClass("highlight");
    }
    var strickenitem = $("table.item-table tbody tr.strickenitem");
    if (strickenitem) {
        strickenitem.toggleClass("highlight");
    }
    SetHighlightLabel();
}
function HideHighlight() {
    $("nav.menu-options li a.enable-highlight").removeClass('enabled');
    var content = $("span#content");
    if (content) {
        content.removeClass("highlight");
    }
    var langarea = $("span.item-languagearea");
    if (langarea) {
        langarea.removeClass("highlight");
    }
    var newitem = $("table.item-table tbody tr.newitem");
    if (newitem) {
        newitem.removeClass("highlight");
    }
    var strickenitem = $("table.item-table tbody tr.strickenitem");
    if (strickenitem) {
        strickenitem.removeClass("highlight");
    }
    SetHighlightLabel();
}
function ShowHighlight() {
    $("nav.menu-options li a.enable-highlight").addClass('enabled');
    var content = $("span#content");
    if (content) {
        content.addClass("highlight");
    }
    var langarea = $("span.item-languagearea");
    if (langarea) {
        langarea.addClass("highlight");
    }
    var newitem = $("table.item-table tbody tr.newitem");
    if (newitem) {
        newitem.addClass("highlight");
    }
    var strickenitem = $("table.item-table tbody tr.strickenitem");
    if (strickenitem) {
        strickenitem.addClass("highlight");
    }
    SetHighlightLabel();
}

$(document).ready(function () {


    if (typeof (Storage) !== "undefined") {
        if (sessionStorage.highlight == "enabled") {
            ShowHighlight();
        } else {
            HideHighlight();
        };
    }
    $("nav.menu-options li:not(.highlight-disabled) a.enable-highlight").on("click", function (e) {
        ToggleHighlight();
        e.preventDefault();
        return false;
    });


    /// John's "Scroll Top" for jQuery DataTables
    $(window).scroll(function (event) {
        $('.content-header-menu.affix').css("width", $('.dataTable').width());
        if ($(this).scrollTop() > 100) {
            $('.scroll_top').fadeIn();
        } else {
            $('.scroll_top').fadeOut();
        }
    });
    $('.scroll_top').click(function () {
        $("html, body").animate({
            scrollTop: 0
        }, 600);
        return false;
    });

    if (typeof (Storage) !== "undefined") {
        if (sessionStorage.help != "closed") {
            $("div.help-alert").show();
        };
        $("div.help-alert .close").click(function (e) {
            $("div.help-alert").hide();
            sessionStorage.help = "closed";
        });
    } else {
        // Sorry! No Web Storage support..
        if (Cookies.get('help') != 'closed') {
            $("div.help-alert").show();
        };
        $.getScript("jquery.cookie.js", function () {
            Cookies.set('help', 'closed');
            $("div.help-alert").hide();
        });
    }

    if ($(window).width() > 985) {

        $('.btn-success').fancybox({
            type: "iframe",
            'width': 800,
            'height': 715,
            'padding': 0,
            'showCloseButton': false,
            'scrolling': 'no',
            onComplete: function () {
                $('#fancybox-frame').focus();

            }
        });

        $('.fancybox').fancybox({
            type: "iframe",
            'width': 800,
            'height': 715,
            'padding': 0,
            'showCloseButton': false,
            'scrolling': 'no',
            onComplete: function () {
                $('#fancybox-frame').focus();
            }
        });

        $('.email-fancybox').fancybox({
            type: "iframe",
            'width': 800,
            'height': 640,
            'padding': 0,
            'showCloseButton': false,
            'scrolling': 'no',
            onComplete: function () {
                $('#fancybox-frame').focus();
            }
        });

        $('.feedback').fancybox({
            type: "iframe",
            'width': 800,
            'height': 715,
            'padding': 0,
            'showCloseButton': false,
            'scrolling': 'no',
            onComplete: function () {
                $('#fancybox-frame').focus();
            }
        });

        $('.btn-fb').fancybox({
            type: "iframe",
            'width': 800,
            'height': 715,
            'padding': 0,
            'showCloseButton': false,
            'scrolling': 'no',
            onComplete: function () {
                $('#fancybox-frame').focus();
            }
        });

        $('.reportClick').click(function (event) {
            //do something
            return false;
        });
    }
});