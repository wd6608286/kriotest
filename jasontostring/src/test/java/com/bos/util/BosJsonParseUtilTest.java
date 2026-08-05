package com.bos.util;

import com.bos.model.EntrySubTableVO;
import com.bos.model.MainFieldVO;
import com.bos.model.ParseResult;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class BosJsonParseUtilTest {

    @Test
    void shouldParseMainFieldsAndSubTablesFromJson() {
        String json = "{\"Properties\":["
                + "{\"_Type_\":\"TextProp\",\"Name\":\"FName\",\"Alias\":\"FNAME\",\"DisplayName\":{\"zh_CN\":\"名称\"}},"
                + "{\"_Type_\":\"DecimalProp\",\"Name\":\"FAmount\",\"Alias\":\"FAMOUNT\",\"DisplayName\":{\"zh_CN\":\"金额\"}},"
                + "{\"_Type_\":\"EntryProp\",\"Name\":\"FEntity\",\"DisplayName\":{\"zh_CN\":\"分录\"}},"
                + "{\"_Type_\":\"LinkEntryProp\",\"Name\":\"FLink\"},"
                + "{\"_Type_\":\"TextProp\",\"Name\":\"FCalc\",\"DbIgnore\":true,\"DisplayName\":{\"zh_CN\":\"计算字段\"}}"
                + "]}";

        ParseResult result = BosJsonParseUtil.parseTfaCardFin(json);

        List<MainFieldVO> mainFields = result.getMainFieldList();
        List<EntrySubTableVO> subTables = result.getSubTableList();

        assertEquals(2, mainFields.size());
        assertEquals(1, subTables.size());
        assertEquals("FNAME", mainFields.get(0).getDbField());
        assertEquals("名称", mainFields.get(0).getCnComment());
        assertEquals("分录", subTables.get(0).getSubTableCn());
    }

    @Test
    void shouldReturnEmptyResultForEmptyOrInvalidJson() {
        ParseResult emptyResult = BosJsonParseUtil.parseTfaCardFin("");
        ParseResult invalidResult = BosJsonParseUtil.parseTfaCardFin("not-json");

        assertTrue(emptyResult.getMainFieldList().isEmpty());
        assertTrue(emptyResult.getSubTableList().isEmpty());
        assertTrue(invalidResult.getMainFieldList().isEmpty());
        assertTrue(invalidResult.getSubTableList().isEmpty());
    }
}
