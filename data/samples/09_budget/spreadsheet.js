$(document).ready(function () {

    var urlPath = location.protocol + '//' + location.host;
    var spreadsheetModalHeight = 0, spreadsheetModalHeaderHeight = 0;
    if ($('.secretariat-modal-dialog form').height() > 0) {
        spreadsheetModalHeight = $('.secretariat-modal-dialog form').height();
        spreadsheetModalHeaderHeight = $('.secretariat-modal-dialog .modal-header').height();
    } else {
        spreadsheetModalHeight = $('.modal-dialog2 form').height();
        spreadsheetModalHeaderHeight = $('.modal-dialog2 .modal-header').height();
    }
    $('.modal-content').css('height', spreadsheetModalHeight + spreadsheetModalHeaderHeight + 70);

    $('#Download').click(function (event) {
        event.preventDefault();
        $(".preparingReport").show();
        $(".selectionReport").hide();
        $(".errorReport").hide();

        var sFile = RunReport();
    });

});

function RunReport() {
    var _year = $('#hidYear').val();
    var _session = $('#hidSession').val();
    var _bill = $('#hidBill').val();
    var _billType = $('#hidBillType').val();
    var _part = $('#hidPart').val();
    var _shortName = $('#hidShortName').val();
    var _item = $('#hidItem').val();
    var options = $('.spreadsheet-item:checkbox:checked');
    var myOpts = $.map(options, function (option) {
        return option.value;
    });
    if (myOpts == "") {
        myOpts = "0";
    }
    if (myOpts == "0") {
        return "false";
    }

    var win = window.open(GetMiniURL(urlPath + '/download/' + _year + "/" + _session + "/" + _bill + "/" + _billType + "/" + _part + "/" + _shortName + "/" + _item + "/" + myOpts + "/", '_blank'));
    win.focus();
    $(".preparingReport").hide();
    $(".selectionReport").hide();
    $(".errorReport").hide();

}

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