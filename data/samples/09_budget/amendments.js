﻿if (!String.prototype.startsWith) {
    String.prototype.startsWith = function (searchString, position) {
        position = position || 0;
        return this.indexOf(searchString, position) === position;
    };
}
if (!String.prototype.endsWith) {
  String.prototype.endsWith = function(searchString, position) {
      var subjectString = this.toString();
      if (typeof position !== 'number' || !isFinite(position) 
          || Math.floor(position) !== position || position > subjectString.length) {
        position = subjectString.length;
      }
      position -= searchString.length;
      var lastIndex = subjectString.indexOf(searchString, position);
      return lastIndex !== -1 && lastIndex === position;
  };
}

$(document).ready(function () {
    //if (msieversion() == 'true') {
    //    $("input[type=checkbox]").click(function () {
    //        var idSelector = function () { return this.id; };
    //        var sectionsSelected = $(":checkbox.amdmtCheckbox:checked").map(idSelector).get();
            
    //        if (sectionsSelected.toString().length > 1200) {
    //            alert("Unfortunately due to a system limitation in Internet Explorer you may not select any more data to display. Please revise your choices and try again.");
    //            var y = $(this).attr('id');
    //            y = y.replace('|', '\\|')
    //            $('#' + y).attr('checked', false);
    //            $('.' + y).attr('checked', false);
    //        }
    //    });
    //}

    //SetupBBToggles();

    var searchVal = $(".secondary-search .input-sm").val();

    $(".secondary-search .input-sm").on('focus', function(){        
            $(this).attr('placeholder','');
    });
    $(".secondary-search .input-sm").blur(function(){       
            $(this).attr('placeholder','ex. 43, C-1, 3-3.01');
    });
    
    $(".content-footer-menu").hide(); //initially hide, will be toggled in ToggleReport()

    if ($("div.stub").length > 0) {
        $("p.expand-table-dd").hide();
    }

    //$('.nest-menu li').click(function (e) {
    //    $(this).children().children('ul').slideToggle('easeOutExpo', function () {
    //    });
    //});

    //$('#budgetbillsidebar h4').click(function () {
    //    $(".ulBudgetBill").slideToggle('easeOutExpo', function () {
    //        $(this).parent('li').toggleClass('expanded');
    //        $(this).children().children("ul").slideDown();
    //    });
    //});

    //$('#budgetamendmentssidebar h4').click(function () {
    //    $(".ulBudgetAmendments").slideToggle('easeOutExpo', function (e) {
    //        $(this).parent('li').toggleClass('expanded');
    //        $(this).children().children("ul").slideDown();

    //    });
    //});

    //$('#committeereportssidebar h4').click(function () {
    //    $(".ulCommitteeReports").slideToggle('easeOutExpo', function () {
    //        $(this).parent('li').toggleClass('expanded');
    //    });
    //});

    GetSession();

    $('.ddViewOrder').click(function (e) {
        $('.btnViewOrder').html($(this).text() + ' <span class="caret"></span>');
        var _type = $(this).data('type');
        SetSession(_type);
    });

    $('.rptCheckbox').click(function (e) { //this is so the tr doesn't trigger the click event in custom.js
        e.stopPropagation();
    });

    $('#singlebutton').click(function () {
        var idSelector = function () { return this.id; };
        var sectionsSelected = $(":checkbox.amdmtCheckbox:checked").map(idSelector).get();
        var baseURL = location.pathname.replace('/amendments/', '');
        var mbrAmendment = false;
        if (baseURL.indexOf("/mbramendment/") >= 0) {
            mbrAmendment = true;
            baseURL = baseURL.replace('/mbramendment/', '');
        }
        if (sectionsSelected.toString() == '') {
            $.msgBox({
                title: "Report Selection",
                content: "Please select at least one section to create a report!",
                type: "warning",
                buttons: [{ value: "OK" }]
            });
            return false
        };

        window.onbeforeunload = null;
        var miniURL = siteurl;
        if (mbrAmendment)
        {
            miniURL += '/mbramendmentreport/';
        } else {
            miniURL += '/amendmentreport/';
        }
        miniURL += baseURL;
        if (!miniURL.endsWith("/")) { miniURL += "/"; }
        miniURL += sectionsSelected.toString() + '/';
        window.location = GetMiniURL(miniURL);
    });

    if ($('#hidReport').val() == 1) {
        ToggleReport();
    }

    $('.reportClick').click(function (event) {
        ToggleReport();
        $(".report-footer").removeClass("affix-top");
        return false;
    });
    $('.reportClickB').click(function (event) {
        ToggleReport();
        $(".report-footer").removeClass("affix-top");
        return false;
    });

    $('.respGroup').click(function () {
        var x = $(this).prop('checked');
        var y = $(this).attr('id');
        $('.' + y).attr('checked', x);
    });

    $('.open-modal').click(function (e) {
        e.preventDefault();
        var bsid = $(this).data('id');
        var bspart = $(this).data('part');
        var btype = $(this).data('type');
        var bpage = $(this).data('page'); //'bs';

        var btitle = "";
        var btitlehtml = $(this).parent().parent().find('td:first').html();
        if (btitlehtml.indexOf('<em>') >= 0) {
            btitle = btitlehtml.substring(btitlehtml.indexOf('<em>') + 4, btitlehtml.indexOf('</em>')); //use amended name
        } else {
            btitle = $(this).parent().parent().find('td:first').text()
            if (btitle == '') { btitle = $(this).parent().parent().find('th:first').text(); };
        }

        if (bsid == 'Spreadsheet') {
            var idSelector = function () { return this.id; };
            var sectionsSelected = $(":checkbox.amdmtCheckbox:checked").map(idSelector).get();
            var baseURL = location.pathname.replace('/amendments/', '');
            if (sectionsSelected.toString() == '') {
                $.msgBox({
                    title: "Report Selection",
                    content: "Please select at least one section to create a report!",
                    type: "warning",
                    buttons: [{ value: "OK" }]
                });
                return false
            };
            var modal = $('#100256'), modalBody = $('#100256 .modal-body');
            var x = 1;

            var bNum = $('.hidBill').val();
            var bStat = $('.hidStatus').val();
            var title = "Budget Amendments";
            if (bNum != '0' && bStat != '0') title += ": " + bNum + " (" + bStat + ")"

            modal.on('show.bs.modal', function () {
                if (x == 1) {
                    //display a please wait until it loads...
                    modalBody.html("<br /><br /><img src='https://assets.lis.virginia.gov/_images/wait.gif' alt='Please Wait' width=400 height=150 />");
                    var miniURL = siteurl;
                    if (baseURL.indexOf("/mbramendment/") >= 0) {
                        miniURL += '/mbramendmentspreadsheet/'
                    } else {
                        miniURL += '/amendmentspreadsheet/';
                    }
                    baseURL = baseURL.replace('/mbramendment/', '');
                    miniURL += baseURL;
                    if (!miniURL.endsWith("/")) { miniURL += "/"; }
                    miniURL += sectionsSelected.toString() + '/'
                    var url = GetMiniURL(miniURL);
                    modalBody.load(url, function (response, status, xhr) {
                        if (status == "error") {
                            var msg = "The spreadsheet could not be generated at this time.";
                            modalBody.html("<div class=alert-dialog>" + msg + "<br /><span class=details>" + xhr.status + " - " + xhr.statusText + "</span></div>");
                        }
                    });

                    //modalBody.load(url);

                    $('#modaltitle256').html(title);
                    x = 2;
                }
            })
            .modal('show');

            $('#100256').on('hidden.bs.modal', function () {
                var sFile = $('.hidFileName').val();
                //DeleteFile(sFile);
            })

            .modal('show');
        }
    });

});

function GetMiniURL(URL) {
    var val = '';
    $.ajax({
        type: "POST",
        async: false,
        url: siteurl + "/webservice.aspx/MakeMiniUrl",
        data: "{'_url':'" + URL + "'}",
        contentType: "application/json; charset=utf-8",
        dataType: "json",
        success: function (response) {
            val = response.d;
            return val;
        }
    });
    return val;
}

function msieversion() {

    var ua = window.navigator.userAgent;
    var msie = ua.indexOf("MSIE ");

    if (msie > 0 || !!navigator.userAgent.match(/Trident.*rv\:11\./))      // If Internet Explorer, return version number
        //alert(parseInt(ua.substring(msie + 5, ua.indexOf(".", msie))));
        return 'true';
    else                 // If another browser, return 0
        return 'false';

    //return false;
}

function SetupBBToggles() {
    $('ul.ulBudgetBill li li li a').click(function (e) {
        var val = e.currentTarget.href;
        window.location = val;
        return false;
    });

    $('ul.ulBudgetBill li li').click(function (e) {
        toggleAccordiansTOCBB($(this));
        $(this).toggleClass('expanded');
        // return false;
    });

    $('ul.ulBudgetAmendments li li li a').click(function (e) {
        var val = e.currentTarget.href;
        window.location = val;
        return false;
    });

    $('ul.ulBudgetAmendments li li').click(function (e) {
        toggleAccordiansTOCBB($(this));
        $(this).toggleClass('expanded');
        //return false;
    });
    $("#menu li a.active").click(function (e) {
        toggleAccordiansTOCBB($(this));
        $(this).toggleClass('active-expanded');
    });

}

function toggleAccordiansTOCBB(e) {
    $(e).children('ul ul ul').slideToggle('easeOutExpo'); //toggle on just selected
}

function SetViewOrder(orderby) {
    if (orderby == 'A') {
        $('.btnViewOrder').html('By Agency ' + '<span class="caret"></span>');
    } else if (orderby == 'S') {
        $('.btnViewOrder').html('By Secretariat ' + '<span class="caret"></span>');
    } else if (orderby == 'M') {
        $('.btnViewOrder').html('By Member ' + '<span class="caret"></span>');
    } else if (orderby == 'F') {
        $('.btnViewOrder').html('By Floor Action ' + '<span class="caret"></span>');
    } else {
        $('.btnViewOrder').html('Bill Order ' + '<span class="caret"></span>');
    }
}

function GetSession() {
    $.ajax({
        type: "POST",
        url: siteurl + "/webservice.aspx/GetSession",
        data: "{'_Page':'AmendmentsView'}",
        contentType: "application/json; charset=utf-8",
        dataType: "json",
        success: function (response) {
            SetViewOrder(response.d);
        }
    });
}

function SetSession(View) {
    $.ajax({
        type: "POST",
        url: siteurl + "/webservice.aspx/SetSession",
        data: "{'_View':'" + View + "','_Page':'AmendmentsView'}",
        contentType: "application/json; charset=utf-8",
        dataType: "json",
        success: function () {
            location.reload();
            //$('#aspnetForm').submit();
        }
    });
}

$(window).scroll(function () {

    var docHeight = $(".col-md-9.col-md-push-3").height();
    var bodyHeight = docHeight - 600;
    var scroll = $(window).scrollTop();

    if (scroll > bodyHeight) {
        $(".report-footer").addClass("affix-top");
    } else {
        $(".report-footer").removeClass("affix-top");
    }
});
function ToggleReport() {
    var val = $('.rptCheckbox').css('display'); //are the checkboxes currently being displayed or no?
    $('.rptCheckbox').toggle();
    $('.reportClick').reportButtonToggle();
    $(".content-footer-menu").toggle();
    $(".content-footer-menu").toggleClass("report-footer affix");
    if ($('#hidReport').val() == 1) {
        //cancelling report
        $(".feedback").show();
        $(":checkbox.rptCheckbox").prop("checked", false);
        $(".row-extend-table:hidden").find(".rptCheckbox").hide(); //needed to hide checkboxes if user collapsed a group; has to be executed before hiding .row-extend-table!
        $(".row-extend-table:hidden").find(".rptCheckbox").prop("checked", false);

        $(".row-extend").next(".row-extend-table").hide();
        $(".row-extend").removeClass("active");
        window.onbeforeunload = null;
        if (val == 'none') { $('.rptCheckbox').hide(); $('.reportClick').reportButtonToggle();}
        $('#hidReport').val(0);
    } else {
        //creating report
        $(".row-extend").next(".row-extend-table").show();
        $(".row-extend").addClass("active");
        stopReportNavigate();
        $(".feedback").hide();
        $('#hidReport').val(1);
    };

    var docHeight = $(".col-md-9.col-md-push-3").height();
    var bodyHeight = docHeight - 600;
    var winHeight = $(window).height();
    if (winHeight > bodyHeight) {
        $(".report-footer").addClass("affix-top");
    } else {
        $(".report-footer").removeClass("affix-top");
    }
};

function stopReportNavigate() {
    $(window).bind("beforeunload", function (event) {
        return "You are currently trying to Create a Report";
    });
};

$.fn.reportButtonToggle = function () {
    return this.html(function (i, visible) {
        if (visible != '<em class="fa fa-paperclip"></em> Cancel Report') {
            if ($(".expand-table-dd").attr('data-state') == 'close') { $(".expand-table-dd").click(); }
        } else {
            if ($(".expand-table-dd").attr('data-state') != 'close') { $(".expand-table-dd").click(); }
        }
        return (visible == '<em class="fa fa-paperclip"></em> Cancel Report') ? '<em class="fa fa-paperclip"></em> Create a Report' : '<em class="fa fa-paperclip"></em> Cancel Report';
    });
};

$.fn.visibilityToggle = function () {
    return this.css('visibility', function (i, visibility) {
        return (visibility == 'visible') ? 'hidden' : 'visible';
    });
};