package com.jasontostring;

import com.bos.model.EntrySubTableVO;
import com.bos.model.MainFieldVO;
import com.bos.model.ParseResult;
import com.bos.util.BosJsonParseUtil;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;

public class Main {
    private static final String DEFAULT_INPUT_PATH = "C:/Users/jtjk-dell/Desktop/111.jason";

    public static void main(String[] args) {
        String inputPath = args.length > 0 ? args[0] : DEFAULT_INPUT_PATH;
        System.out.println("Parsing JSON file: " + inputPath);

        String jsonText;
        try {
            jsonText = new String(Files.readAllBytes(Paths.get(inputPath)), StandardCharsets.UTF_8);
        } catch (IOException e) {
            System.err.println("Failed to read input file: " + e.getMessage());
            System.exit(1);
            return;
        }

        ParseResult result = BosJsonParseUtil.parseTfaCardFin(jsonText);
        printResult(result);
    }

    private static void printResult(ParseResult result) {
        List<MainFieldVO> mainFields = result.getMainFieldList();
        List<EntrySubTableVO> subTables = result.getSubTableList();

        System.out.println("\n主表字段数量: " + mainFields.size());
        for (MainFieldVO field : mainFields) {
            System.out.printf("- %s | %s | %s\n", field.getDbField(), field.getInnerName(), field.getCnComment());
        }

        System.out.println("\n分录子表数量: " + subTables.size());
        for (EntrySubTableVO subTable : subTables) {
            System.out.printf("- %s | %s\n", subTable.getSubTableName(), subTable.getSubTableCn());
        }
    }
}
