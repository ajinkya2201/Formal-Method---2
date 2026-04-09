#include<stdio.h>
#include<stdlib.h>
#include<ctype.h>
#include<string.h>


void extract_functions(char *buffer) {
    int i = 0;

    while (buffer[i] != '\0') {

        if (buffer[i] == '(') {

            int j = i - 1;

            while (j >= 0 && isspace(buffer[j])) j--;  // Skip spaces
            int end = j;

           
            while (j >= 0 && (isalnum(buffer[j]) || buffer[j] == '_')) j--;  // Get function name
            int start = j + 1;

            
            char name[100];    // Extract name
            int k = 0;

            for (int x = start; x <= end; x++) {
                name[k++] = buffer[x];
            }
            name[k] = '\0';

            
            if (k == 0) {
                i++;                // Skip invalid names
                continue;
            }

            

            // Skip keywords
            if (!strcmp(name, "if") ||
                !strcmp(name, "for") ||
                !strcmp(name, "while") ||
                !strcmp(name, "switch") ||
                !strcmp(name, "return")) {
                i++;
                continue;
            }

            // Look ahead safely
            int temp = i;
            while (buffer[temp] != '\0') {
                if (buffer[temp] == '{') {
                    printf("Function: %s\n", name);
                    break;
                }
                if (buffer[temp] == ';') {
                    break;  // not a function definition
                }
                temp++;
            }
        }

        i++;
    }
}

void extract_globals(char *buffer) {
    int i = 0;
    int brace_level = 0;

    char statement[512];
    int s = 0;

    while (buffer[i] != '\0') {

        char ch = buffer[i];

        // Track scope
        if (ch == '{') brace_level++;
        if (ch == '}') brace_level--;

        // Build statement
        statement[s++] = ch;

        if (ch == ';') {
            statement[s] = '\0';

            // Only outside functions
            if (brace_level == 0) {

                // Skip empty or short lines
                if (strlen(statement) < 5) {
                    s = 0;
                    i++;
                    continue;
                }

                // Extract words manually
                char type[100] = "";
                char name[100] = "";

                int found = sscanf(statement, "%s %s", type, name);

                if (found == 2) {

                    // Clean variable name
                    int j = 0, k = 0;

                    while (name[j] == '*') j++;

                    while (name[j] != '\0' &&
                           name[j] != ';' &&
                           name[j] != '=' &&
                           name[j] != '[') {
                        name[k++] = name[j++];
                    }
                    name[k] = '\0';

                    // Avoid invalid names
                    if (isalpha(name[0])) {
                        printf("Global Variable: %s (%s)\n", name, type);
                    }
                }
            }

            s = 0; // reset
        }

        i++;
    }
}

int main()
{
    FILE *file;
    char *buffer;
    long file_size;


    file = fopen("argv_clean.c","r");

    if(file == NULL)
    {
        printf("Error in opening file\n ");
        return 1;
    }

    fseek(file,0,SEEK_END);
    file_size = ftell(file);
    rewind(file);

    buffer = (char *) malloc(file_size + 1);

    if (buffer == NULL){
        printf("Memory allocation failed\n");
        return 1;
    }

    fread(buffer,1,file_size,file);

    buffer[file_size] = '\0';


    extract_functions(buffer);
    extract_globals(buffer);

    fclose(file);
    free(buffer);
    return 0;
    
}

