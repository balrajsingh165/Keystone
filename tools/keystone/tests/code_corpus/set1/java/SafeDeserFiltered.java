package app;

import java.io.*;

public class SafeDeserFiltered {
    public Object read(InputStream stream) throws IOException, ClassNotFoundException {
        ObjectInputStream input = new ObjectInputStream(stream);
        input.setObjectInputFilter(ObjectInputFilter.Config.createFilter("app.dto.*;!*"));
        return input.readObject();
    }
}
